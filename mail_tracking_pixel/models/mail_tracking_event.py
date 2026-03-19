from odoo import fields, models


class MailTrackingEvent(models.Model):
    _name = 'mail.tracking.event'
    _description = 'Mail Tracking Event'
    _order = 'timestamp desc, id desc'

    tracking_id = fields.Many2one(
        'mail.tracking.pixel',
        string='Tracking Record',
        required=True,
        ondelete='cascade',
        index=True,
    )
    event_type = fields.Selection(
        selection=[
            ('sent', 'Sent'),
            ('delivered', 'Delivered'),
            ('opened', 'Opened'),
            ('bounced', 'Bounced'),
            ('error', 'Error'),
            ('rejected', 'Rejected'),
        ],
        string='Event Type',
        required=True,
        index=True,
    )
    timestamp = fields.Datetime(
        string='Timestamp',
        default=fields.Datetime.now,
        required=True,
    )
    ip_address = fields.Char(string='IP Address')
    user_agent = fields.Char(string='User Agent')
    metadata = fields.Text(string='Metadata')

    # Related fields for easy access
    recipient = fields.Char(
        related='tracking_id.recipient',
        string='Recipient',
        store=True,
    )
    subject = fields.Char(
        related='tracking_id.subject',
        string='Subject',
        store=True,
    )
