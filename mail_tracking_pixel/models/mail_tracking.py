import uuid
import logging

from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


class MailTrackingPixel(models.Model):
    _name = 'mail.tracking.pixel'
    _description = 'Mail Tracking Pixel'
    _order = 'sent_datetime desc, id desc'
    _rec_name = 'display_name'

    display_name = fields.Char(
        string='Name',
        compute='_compute_display_name',
        store=True,
    )
    token = fields.Char(
        string='Tracking Token',
        required=True,
        readonly=True,
        index=True,
        copy=False,
        default=lambda self: str(uuid.uuid4()),
    )
    mail_id = fields.Many2one(
        'mail.mail',
        string='Mail',
        ondelete='set null',
        index=True,
    )
    message_id = fields.Many2one(
        'mail.message',
        string='Message',
        ondelete='set null',
        index=True,
    )
    partner_id = fields.Many2one(
        'res.partner',
        string='Recipient Partner',
        ondelete='set null',
        index=True,
    )
    sender = fields.Char(string='Sender Email')
    recipient = fields.Char(string='Recipient Email', index=True)
    subject = fields.Char(string='Subject')
    state = fields.Selection(
        selection=[
            ('sent', 'Sent'),
            ('delivered', 'Delivered'),
            ('opened', 'Opened'),
            ('error', 'Error'),
            ('rejected', 'Rejected'),
            ('bounced', 'Bounced'),
        ],
        string='Status',
        default='sent',
        required=True,
        index=True,
        tracking=True,
    )
    sent_datetime = fields.Datetime(
        string='Sent Date',
        default=fields.Datetime.now,
    )
    open_datetime = fields.Datetime(
        string='First Opened',
        readonly=True,
    )
    last_open_datetime = fields.Datetime(
        string='Last Opened',
        readonly=True,
    )
    open_count = fields.Integer(
        string='Open Count',
        default=0,
        readonly=True,
    )
    user_agent = fields.Char(
        string='User Agent',
        readonly=True,
    )
    ip_address = fields.Char(
        string='IP Address',
        readonly=True,
    )
    error_description = fields.Text(
        string='Error Description',
        readonly=True,
    )
    event_ids = fields.One2many(
        'mail.tracking.event',
        'tracking_id',
        string='Tracking Events',
    )
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        default=lambda self: self.env.company,
    )
    author_id = fields.Many2one(
        'res.users',
        string='Sent By',
        default=lambda self: self.env.user,
    )

    @api.depends('subject', 'recipient')
    def _compute_display_name(self):
        for record in self:
            parts = []
            if record.subject:
                parts.append(record.subject[:50])
            if record.recipient:
                parts.append(record.recipient)
            record.display_name = ' → '.join(parts) if parts else _('Tracking #%s', record.id or '')

    def _process_open(self, ip_address=None, user_agent=None):
        """Process an email open event from the tracking pixel."""
        self.ensure_one()
        now = fields.Datetime.now()

        vals = {
            'last_open_datetime': now,
            'open_count': self.open_count + 1,
        }
        if ip_address:
            vals['ip_address'] = ip_address
        if user_agent:
            vals['user_agent'] = user_agent
        if not self.open_datetime:
            vals['open_datetime'] = now
        if self.state in ('sent', 'delivered'):
            vals['state'] = 'opened'

        self.sudo().write(vals)

        # Create tracking event
        self.env['mail.tracking.event'].sudo().create({
            'tracking_id': self.id,
            'event_type': 'opened',
            'timestamp': now,
            'ip_address': ip_address or '',
            'user_agent': user_agent or '',
        })

        # Send notification to the author if configured
        self._notify_open()

        _logger.info(
            'Mail tracking pixel opened: token=%s, recipient=%s, ip=%s',
            self.token, self.recipient, ip_address,
        )

    def _notify_open(self):
        """Send a bus notification to the email author when an email is opened."""
        self.ensure_one()
        notify_enabled = self.env['ir.config_parameter'].sudo().get_param(
            'mail_tracking_pixel.notify_open', 'True'
        )
        if notify_enabled != 'True':
            return

        if not self.author_id:
            return

        self.env['bus.bus']._sendone(
            self.author_id.partner_id,
            'mail_tracking_pixel/open',
            {
                'tracking_id': self.id,
                'subject': self.subject or _('(No Subject)'),
                'recipient': self.recipient or '',
                'open_count': self.open_count,
                'timestamp': fields.Datetime.to_string(self.last_open_datetime),
            },
        )

    def _process_error(self, error_type='error', description=None):
        """Record a delivery error for this tracking record."""
        self.ensure_one()
        now = fields.Datetime.now()

        self.sudo().write({
            'state': error_type,
            'error_description': description or '',
        })

        self.env['mail.tracking.event'].sudo().create({
            'tracking_id': self.id,
            'event_type': error_type,
            'timestamp': now,
            'metadata': description or '',
        })

        _logger.warning(
            'Mail tracking error: token=%s, type=%s, description=%s',
            self.token, error_type, description,
        )
