import logging
import re
import uuid

from odoo import api, fields, models

_logger = logging.getLogger(__name__)

# Minimal 1x1 transparent GIF (47 bytes) as hex
TRANSPARENT_GIF_HEX = (
    '47494638396101000100800000'
    'ffffff00000021f90401000000'
    '002c00000000010001000002024401003b'
)


class MailMail(models.Model):
    _inherit = 'mail.mail'

    tracking_pixel_ids = fields.One2many(
        'mail.tracking.pixel',
        'mail_id',
        string='Tracking Pixels',
    )
    tracking_token = fields.Char(
        string='Tracking Token',
        copy=False,
    )

    def _is_tracking_enabled(self):
        """Check if mail tracking is enabled in settings."""
        return self.env['ir.config_parameter'].sudo().get_param(
            'mail_tracking_pixel.tracking_enabled', 'True'
        ) == 'True'

    def _get_tracking_pixel_url(self, token):
        """Build the full tracking pixel URL."""
        base_url = self.env['ir.config_parameter'].sudo().get_param(
            'mail_tracking_pixel.base_url', ''
        )
        if not base_url:
            base_url = self.env['ir.config_parameter'].sudo().get_param(
                'web.base.url', 'http://localhost:8069'
            )
        return f'{base_url}/mail/tracking/open/{token}'

    def _inject_tracking_pixel(self, body, token):
        """Inject the tracking pixel <img> tag into the email HTML body."""
        if not body or not token:
            return body

        pixel_url = self._get_tracking_pixel_url(token)
        pixel_tag = (
            f'<img src="{pixel_url}" '
            f'alt="" width="1" height="1" '
            f'style="display:block;width:1px;height:1px;border:0;" />'
        )

        # Insert before </body> if present, otherwise append
        if re.search(r'</body>', body, re.IGNORECASE):
            body = re.sub(
                r'(</body>)',
                f'{pixel_tag}\\1',
                body,
                count=1,
                flags=re.IGNORECASE,
            )
        else:
            body += pixel_tag

        return body

    def _create_tracking_record(self, mail):
        """Create a mail.tracking.pixel record for the given mail."""
        token = str(uuid.uuid4())
        partner = mail.recipient_ids[:1] if mail.recipient_ids else None

        vals = {
            'token': token,
            'mail_id': mail.id,
            'message_id': mail.mail_message_id.id if mail.mail_message_id else False,
            'partner_id': partner.id if partner else False,
            'sender': mail.email_from or '',
            'recipient': mail.email_to or '',
            'subject': mail.subject or '',
            'state': 'sent',
            'sent_datetime': fields.Datetime.now(),
            'author_id': self.env.user.id,
        }
        tracking = self.env['mail.tracking.pixel'].sudo().create(vals)

        # Create 'sent' event
        self.env['mail.tracking.event'].sudo().create({
            'tracking_id': tracking.id,
            'event_type': 'sent',
        })

        return tracking, token

    def _send(self, auto_commit=False, raise_exception=False, smtp_session=None):
        """Override to inject tracking pixel into outgoing emails."""
        if not self._is_tracking_enabled():
            return super()._send(
                auto_commit=auto_commit,
                raise_exception=raise_exception,
                smtp_session=smtp_session,
            )

        for mail in self:
            if mail.body_html:
                tracking, token = mail._create_tracking_record(mail)
                mail.tracking_token = token
                mail.body_html = mail._inject_tracking_pixel(mail.body_html, token)

        return super()._send(
            auto_commit=auto_commit,
            raise_exception=raise_exception,
            smtp_session=smtp_session,
        )

    def _postprocess_sent_message(self, success_pids, failure_reason=False, failure_type=None):
        """Update tracking status based on send result."""
        res = super()._postprocess_sent_message(
            success_pids,
            failure_reason=failure_reason,
            failure_type=failure_type,
        )

        for mail in self:
            if not mail.tracking_pixel_ids:
                continue

            for tracking in mail.tracking_pixel_ids:
                if failure_reason or failure_type:
                    error_type = 'bounced' if failure_type == 'bounce' else 'error'
                    tracking._process_error(
                        error_type=error_type,
                        description=failure_reason or '',
                    )
                else:
                    tracking.sudo().write({'state': 'delivered'})
                    self.env['mail.tracking.event'].sudo().create({
                        'tracking_id': tracking.id,
                        'event_type': 'delivered',
                    })

        return res
