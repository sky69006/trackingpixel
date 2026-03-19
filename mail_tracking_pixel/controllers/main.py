import base64
import logging

from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)

# Minimal 1x1 transparent GIF (43 bytes)
PIXEL_GIF = base64.b64decode(
    'R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'
)

# Headers to prevent caching so each open is tracked
NO_CACHE_HEADERS = {
    'Content-Type': 'image/gif',
    'Cache-Control': 'no-store, no-cache, must-revalidate, max-age=0',
    'Pragma': 'no-cache',
    'Expires': '0',
}


class MailTrackingController(http.Controller):

    @http.route(
        '/mail/tracking/open/<string:token>',
        type='http',
        auth='public',
        methods=['GET'],
        csrf=False,
    )
    def tracking_pixel_open(self, token, **kwargs):
        """Serve the tracking pixel and record the open event.

        This endpoint is called when an email client loads the embedded
        tracking pixel image. It logs the open event and returns a
        1x1 transparent GIF.
        """
        try:
            tracking = request.env['mail.tracking.pixel'].sudo().search([
                ('token', '=', token),
            ], limit=1)

            if tracking:
                ip_address = request.httprequest.remote_addr or ''
                user_agent = request.httprequest.user_agent.string if request.httprequest.user_agent else ''
                tracking._process_open(
                    ip_address=ip_address,
                    user_agent=user_agent,
                )
        except Exception:
            _logger.exception('Error processing tracking pixel open for token: %s', token)

        # Always return the pixel image regardless of token validity
        return request.make_response(
            PIXEL_GIF,
            headers=list(NO_CACHE_HEADERS.items()),
        )
