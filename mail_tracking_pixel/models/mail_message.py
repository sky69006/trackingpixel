from odoo import api, fields, models


class MailMessage(models.Model):
    _inherit = 'mail.message'

    tracking_pixel_ids = fields.One2many(
        'mail.tracking.pixel',
        'message_id',
        string='Tracking Pixels',
    )
    tracking_status = fields.Selection(
        selection=[
            ('unknown', 'Unknown'),
            ('sent', 'Sent'),
            ('delivered', 'Delivered'),
            ('opened', 'Opened'),
            ('error', 'Error'),
            ('bounced', 'Bounced'),
            ('rejected', 'Rejected'),
        ],
        string='Tracking Status',
        compute='_compute_tracking_status',
        store=True,
    )

    @api.depends('tracking_pixel_ids', 'tracking_pixel_ids.state')
    def _compute_tracking_status(self):
        for message in self:
            pixels = message.tracking_pixel_ids
            if not pixels:
                message.tracking_status = 'unknown'
                continue

            # Priority: error/bounced > opened > delivered > sent
            states = set(pixels.mapped('state'))
            if states & {'error', 'rejected'}:
                message.tracking_status = 'error'
            elif 'bounced' in states:
                message.tracking_status = 'bounced'
            elif 'opened' in states:
                message.tracking_status = 'opened'
            elif 'delivered' in states:
                message.tracking_status = 'delivered'
            elif 'sent' in states:
                message.tracking_status = 'sent'
            else:
                message.tracking_status = 'unknown'

    def _message_format(self, format_reply=True, msg_vals=None):
        """Extend message format to include tracking info."""
        result = super()._message_format(format_reply=format_reply, msg_vals=msg_vals)
        tracking_data = {}
        tracking_pixels = self.env['mail.tracking.pixel'].sudo().search([
            ('message_id', 'in', self.ids),
        ])
        for pixel in tracking_pixels:
            tracking_data.setdefault(pixel.message_id.id, []).append({
                'id': pixel.id,
                'recipient': pixel.recipient,
                'state': pixel.state,
                'open_count': pixel.open_count,
                'open_datetime': fields.Datetime.to_string(pixel.open_datetime) if pixel.open_datetime else False,
                'sent_datetime': fields.Datetime.to_string(pixel.sent_datetime) if pixel.sent_datetime else False,
            })

        for message_dict in result:
            message_dict['tracking_pixels'] = tracking_data.get(message_dict['id'], [])

        return result
