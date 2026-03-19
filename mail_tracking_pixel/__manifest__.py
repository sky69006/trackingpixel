{
    'name': 'Mail Tracking Pixel',
    'version': '19.0.1.0.0',
    'category': 'Mail',
    'summary': 'Track sent emails with delivery status, read receipts, and open tracking via embedded pixel',
    'description': """
Mail Tracking Pixel
===================
Track outgoing emails with embedded tracking pixels. Features include:
- Delivery status monitoring (sent, delivered, opened, failed, bounced)
- Read receipts via 1x1 transparent tracking pixel
- Real-time notifications when emails are opened
- Comprehensive filtering by subject, sender, recipient, date, and status
- Tracking event log with IP and user-agent details
- Easy setup via Settings
    """,
    'author': 'Odoo Engineering',
    'website': '',
    'license': 'LGPL-3',
    'depends': [
        'mail',
        'base_setup',
    ],
    'data': [
        'security/mail_tracking_security.xml',
        'security/ir.model.access.csv',
        'data/mail_tracking_data.xml',
        'views/mail_tracking_views.xml',
        'views/mail_tracking_event_views.xml',
        'views/res_config_settings_views.xml',
        'views/menu.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'mail_tracking_pixel/static/src/js/tracking_status.js',
            'mail_tracking_pixel/static/src/xml/tracking_status.xml',
            'mail_tracking_pixel/static/src/css/tracking_status.css',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
}
