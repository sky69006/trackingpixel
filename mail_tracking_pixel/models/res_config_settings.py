from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    mail_tracking_enabled = fields.Boolean(
        string='Enable Mail Tracking',
        config_parameter='mail_tracking_pixel.tracking_enabled',
        default=True,
    )
    mail_tracking_notify_open = fields.Boolean(
        string='Notify on Email Open',
        config_parameter='mail_tracking_pixel.notify_open',
        default=True,
        help='Send a notification to the email author when a recipient opens an email.',
    )
    mail_tracking_base_url = fields.Char(
        string='Tracking Base URL',
        config_parameter='mail_tracking_pixel.base_url',
        help='Custom base URL for tracking pixel. Leave empty to use the system web.base.url.',
    )
