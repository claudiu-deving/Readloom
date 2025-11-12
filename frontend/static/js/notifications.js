/**
 * In-App Notification System
 * Replaces browser alerts, confirms, and other popups with elegant toast notifications
 */

class NotificationManager {
    constructor() {
        this.container = null;
        this.notifications = [];
        this.initContainer();
    }

    initContainer() {
        // Create notification container if it doesn't exist
        if (!document.getElementById('notification-container')) {
            const container = document.createElement('div');
            container.id = 'notification-container';
            container.className = 'notification-container';
            document.body.appendChild(container);
            this.container = container;
        } else {
            this.container = document.getElementById('notification-container');
        }
    }

    /**
     * Show a notification
     * @param {string} message - Notification message
     * @param {string} type - Type: 'success', 'error', 'warning', 'info'
     * @param {number} duration - Duration in ms (0 = no auto-dismiss)
     * @param {function} onClose - Callback when notification closes
     * @param {boolean} showTimer - Whether to show the timer (default: true for non-confirmation notifications)
     */
    show(message, type = 'info', duration = 5000, onClose = null, showTimer = true) {
        const notification = document.createElement('div');
        const id = `notification-${Date.now()}-${Math.random()}`;
        notification.id = id;
        notification.className = `notification notification-${type}`;

        // Icon mapping
        const icons = {
            success: 'fas fa-check-circle',
            error: 'fas fa-exclamation-circle',
            warning: 'fas fa-exclamation-triangle',
            info: 'fas fa-info-circle'
        };

        // Calculate timer display (only show if showTimer is true and duration > 0)
        const timerDuration = (showTimer && duration > 0) ? Math.ceil(duration / 1000) : 0;

        notification.innerHTML = `
            <div class="notification-content">
                <i class="notification-icon ${icons[type]}"></i>
                <div class="notification-body">
                    <span class="notification-message">${this.escapeHtml(message)}</span>
                    ${timerDuration > 0 ? `<div class="notification-timer"><span class="timer-value">${timerDuration}</span>s</div>` : ''}
                </div>
                <button class="notification-close" aria-label="Close notification">
                    <i class="fas fa-times"></i>
                </button>
            </div>
        `;

        // Close button handler
        notification.querySelector('.notification-close').addEventListener('click', () => {
            this.dismiss(id, onClose);
        });

        // Add to container
        this.container.appendChild(notification);
        this.notifications.push(id);

        // Trigger animation
        setTimeout(() => {
            notification.classList.add('show');
        }, 10);

        // Timer countdown
        if (duration > 0) {
            let remaining = timerDuration;
            const timerElement = notification.querySelector('.timer-value');
            
            const countdownInterval = setInterval(() => {
                remaining--;
                if (timerElement) {
                    timerElement.textContent = remaining;
                }
                if (remaining <= 0) {
                    clearInterval(countdownInterval);
                }
            }, 1000);

            // Auto-dismiss
            setTimeout(() => {
                clearInterval(countdownInterval);
                this.dismiss(id, onClose);
            }, duration);
        }

        return id;
    }

    /**
     * Show success notification
     */
    success(message, duration = 3000, onClose = null) {
        return this.show(message, 'success', duration, onClose);
    }

    /**
     * Show error notification
     */
    error(message, duration = 5000, onClose = null) {
        return this.show(message, 'error', duration, onClose);
    }

    /**
     * Show warning notification
     */
    warning(message, duration = 4000, onClose = null) {
        return this.show(message, 'warning', duration, onClose);
    }

    /**
     * Show info notification
     */
    info(message, duration = 4000, onClose = null) {
        return this.show(message, 'info', duration, onClose);
    }

    /**
     * Show confirmation dialog
     * @param {string} message - Confirmation message
     * @param {function} onConfirm - Callback if user confirms
     * @param {function} onCancel - Callback if user cancels
     */
    confirm(message, onConfirm = null, onCancel = null) {
        return new Promise((resolve) => {
            // Create overlay
            const overlay = document.createElement('div');
            const overlayId = `overlay-${Date.now()}-${Math.random()}`;
            overlay.id = overlayId;
            overlay.className = 'notification-overlay';

            // Create modal
            const modal = document.createElement('div');
            const id = `confirm-${Date.now()}-${Math.random()}`;
            modal.id = id;
            modal.className = 'notification-modal notification-confirm';

            modal.innerHTML = `
                <div class="notification-content">
                    <i class="notification-icon fas fa-question-circle"></i>
                    <span class="notification-message">${this.escapeHtml(message)}</span>
                    <div class="notification-actions">
                        <button class="btn btn-sm btn-secondary notification-cancel">Cancel</button>
                        <button class="btn btn-sm btn-primary notification-confirm">Confirm</button>
                    </div>
                </div>
            `;

            // Confirm button
            modal.querySelector('.notification-confirm').addEventListener('click', () => {
                this.dismissConfirm(overlayId, id);
                if (onConfirm) onConfirm();
                resolve(true);
            });

            // Cancel button
            modal.querySelector('.notification-cancel').addEventListener('click', () => {
                this.dismissConfirm(overlayId, id);
                if (onCancel) onCancel();
                resolve(false);
            });

            // Click overlay to cancel
            overlay.addEventListener('click', (e) => {
                if (e.target === overlay) {
                    this.dismissConfirm(overlayId, id);
                    if (onCancel) onCancel();
                    resolve(false);
                }
            });

            // Add to body
            document.body.appendChild(overlay);
            document.body.appendChild(modal);

            // Trigger animation
            setTimeout(() => {
                overlay.classList.add('show');
                modal.classList.add('show');
            }, 10);
        });
    }

    /**
     * Dismiss confirmation dialog
     */
    dismissConfirm(overlayId, modalId) {
        const overlay = document.getElementById(overlayId);
        const modal = document.getElementById(modalId);

        if (overlay) {
            overlay.classList.remove('show');
        }
        if (modal) {
            modal.classList.remove('show');
        }

        setTimeout(() => {
            if (overlay && overlay.parentNode) {
                overlay.parentNode.removeChild(overlay);
            }
            if (modal && modal.parentNode) {
                modal.parentNode.removeChild(modal);
            }
        }, 300);
    }

    /**
     * Dismiss a notification
     */
    dismiss(id, callback = null) {
        const notification = document.getElementById(id);
        if (notification) {
            notification.classList.remove('show');
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
                this.notifications = this.notifications.filter(n => n !== id);
                if (callback) callback();
            }, 300);
        }
    }

    /**
     * Escape HTML to prevent XSS
     */
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    /**
     * Clear all notifications
     */
    clearAll() {
        this.notifications.forEach(id => {
            this.dismiss(id);
        });
    }
}

// Global notification manager instance
const notificationManager = new NotificationManager();

// Helper functions for easy access
function showSuccess(message, duration = 5000) {
    return notificationManager.success(message, duration);
}

function showError(message, duration = 5000) {
    return notificationManager.error(message, duration);
}

function showWarning(message, duration = 5000) {
    return notificationManager.warning(message, duration);
}

function showInfo(message, duration = 5000) {
    return notificationManager.info(message, duration);
}

function showConfirm(message, onConfirm, onCancel) {
    return notificationManager.confirm(message, onConfirm, onCancel);
}

/**
 * Show a popup notification without timer (confirmation boxes)
 */
function showPopup(message, type = 'info', onClose = null) {
    return notificationManager.show(message, type, 0, onClose, false);
}

// Override browser alert, confirm, and prompt
window.alert = function(message) {
    showPopup(message, 'info'); // Popup without timer
};

window.confirm = function(message) {
    return showConfirm(message);
};

// Export for use in modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        notificationManager,
        showSuccess,
        showError,
        showWarning,
        showInfo,
        showConfirm,
        showPopup
    };
}
