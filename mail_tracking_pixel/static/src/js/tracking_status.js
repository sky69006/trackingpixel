/** @odoo-module **/

import { Message } from "@mail/core/common/message";
import { patch } from "@web/core/utils/patch";

patch(Message.prototype, {
    /**
     * Get tracking pixel data for this message.
     * @returns {Array} tracking pixel records
     */
    get trackingPixels() {
        return this.props.message.trackingPixels || [];
    },

    /**
     * Check if this message has tracking data.
     * @returns {boolean}
     */
    get hasTrackingData() {
        return this.trackingPixels.length > 0;
    },

    /**
     * Get the CSS class for a tracking status badge.
     * @param {string} state - tracking state
     * @returns {string} CSS class
     */
    getTrackingBadgeClass(state) {
        const classes = {
            opened: "o_tracking_status_opened",
            delivered: "o_tracking_status_delivered",
            sent: "o_tracking_status_sent",
            error: "o_tracking_status_error",
            bounced: "o_tracking_status_bounced",
            rejected: "o_tracking_status_error",
        };
        return classes[state] || "o_tracking_status_unknown";
    },

    /**
     * Get the icon class for a tracking status.
     * @param {string} state - tracking state
     * @returns {string} Font Awesome icon class
     */
    getTrackingIconClass(state) {
        const icons = {
            opened: "fa-envelope-open",
            delivered: "fa-check-circle",
            sent: "fa-clock-o",
            error: "fa-times-circle",
            bounced: "fa-exclamation-triangle",
            rejected: "fa-ban",
        };
        return icons[state] || "fa-question-circle";
    },

    /**
     * Get human-readable label for a tracking status.
     * @param {string} state - tracking state
     * @returns {string} label
     */
    getTrackingLabel(state) {
        const labels = {
            opened: "Opened",
            delivered: "Delivered",
            sent: "Sent",
            error: "Error",
            bounced: "Bounced",
            rejected: "Rejected",
        };
        return labels[state] || "Unknown";
    },

    /**
     * Get tooltip text for a tracking pixel.
     * @param {Object} pixel - tracking pixel data
     * @returns {string} tooltip text
     */
    getTrackingTooltip(pixel) {
        const parts = [this.getTrackingLabel(pixel.state)];
        if (pixel.recipient) {
            parts.push(`To: ${pixel.recipient}`);
        }
        if (pixel.open_count > 0) {
            parts.push(`Opened ${pixel.open_count} time(s)`);
        }
        if (pixel.open_datetime) {
            parts.push(`First opened: ${pixel.open_datetime}`);
        }
        return parts.join("\n");
    },
});
