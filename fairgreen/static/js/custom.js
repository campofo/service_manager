// Custom JavaScript for Fairgreen Service Management System

// Theme Management System
const Theme = {
    key: 'fgl-theme',
    
    init() {
        // Get saved theme or default to 'light' as the new default
        const stored = localStorage.getItem(this.key) || 'light';
        document.documentElement.setAttribute('data-bs-theme', stored);
        this.updateToggleIcon(stored);
        this.updateTooltip(stored);
    },
    
    toggle() {
        const currentTheme = document.documentElement.getAttribute('data-bs-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        
        // Apply the new theme
        document.documentElement.setAttribute('data-bs-theme', newTheme);
        localStorage.setItem(this.key, newTheme);
        
        // Update UI elements
        this.updateToggleIcon(newTheme);
        this.updateTooltip(newTheme);
        
        // Add a smooth transition effect
        document.body.style.transition = 'background-color 0.3s ease, color 0.3s ease';
        setTimeout(() => {
            document.body.style.transition = '';
        }, 300);
    },
    
    updateToggleIcon(theme) {
        const icon = document.getElementById('theme-toggle-icon');
        if (icon) {
            icon.className = theme === 'dark' ? 'bi bi-sun' : 'bi bi-moon';
        }
    },
    
    updateTooltip(theme) {
        const button = document.getElementById('theme-toggle');
        if (button) {
            const tooltip = bootstrap.Tooltip.getInstance(button);
            const newTitle = `Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`;
            button.setAttribute('title', newTitle);
            if (tooltip) {
                tooltip.setContent({ '.tooltip-inner': newTitle });
            }
        }
    }
};

document.addEventListener('DOMContentLoaded', function() {
    // Initialize theme management
    Theme.init();
    
    // Add event listener for theme toggle
    const themeToggle = document.getElementById('theme-toggle');
    if (themeToggle) {
        themeToggle.addEventListener('click', () => Theme.toggle());
    }
    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            if (alert && alert.parentNode) {
                alert.style.transition = 'opacity 0.5s ease-out';
                alert.style.opacity = '0';
                setTimeout(function() {
                    alert.remove();
                }, 500);
            }
        }, 5000);
    });

    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Form validation enhancement
    const forms = document.querySelectorAll('.needs-validation');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // Confirmation dialogs for delete actions
    const deleteButtons = document.querySelectorAll('[data-confirm-delete]');
    deleteButtons.forEach(function(button) {
        button.addEventListener('click', function(event) {
            const message = button.getAttribute('data-confirm-delete') || 'Are you sure you want to delete this item?';
            if (!confirm(message)) {
                event.preventDefault();
            }
        });
    });

    // Search functionality with debouncing
    const searchInputs = document.querySelectorAll('[data-search]');
    searchInputs.forEach(function(input) {
        let timeoutId;
        input.addEventListener('input', function() {
            clearTimeout(timeoutId);
            timeoutId = setTimeout(function() {
                // Implement search logic here
                console.log('Searching for:', input.value);
            }, 300);
        });
    });

    // Status badge styling
    const statusBadges = document.querySelectorAll('.status-badge');
    statusBadges.forEach(function(badge) {
        const status = badge.textContent.toLowerCase().replace(/\s+/g, '-');
        badge.classList.add(`badge-status-${status}`);
    });

    // Inventory status badge styling
    const inventoryBadges = document.querySelectorAll('.inventory-badge');
    inventoryBadges.forEach(function(badge) {
        const status = badge.textContent.toLowerCase().replace(/\s+/g, '-');
        badge.classList.add(`badge-inventory-${status}`);
    });

    // Loading state for forms
    const submitButtons = document.querySelectorAll('form button[type="submit"]');
    submitButtons.forEach(function(button) {
        button.closest('form').addEventListener('submit', function() {
            button.disabled = true;
            button.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Processing...';
        });
    });
});

// Signature pad functionality (to be implemented)
class SignaturePad {
    constructor(canvas) {
        this.canvas = canvas;
        this.context = canvas.getContext('2d');
        this.isDrawing = false;
        this.lastX = 0;
        this.lastY = 0;
        
        this.setupEventListeners();
    }
    
    setupEventListeners() {
        this.canvas.addEventListener('mousedown', this.startDrawing.bind(this));
        this.canvas.addEventListener('mousemove', this.draw.bind(this));
        this.canvas.addEventListener('mouseup', this.stopDrawing.bind(this));
        this.canvas.addEventListener('mouseout', this.stopDrawing.bind(this));
        
        // Touch events for mobile
        this.canvas.addEventListener('touchstart', this.handleTouch.bind(this));
        this.canvas.addEventListener('touchmove', this.handleTouch.bind(this));
        this.canvas.addEventListener('touchend', this.stopDrawing.bind(this));
    }
    
    startDrawing(e) {
        this.isDrawing = true;
        const rect = this.canvas.getBoundingClientRect();
        this.lastX = e.clientX - rect.left;
        this.lastY = e.clientY - rect.top;
    }
    
    draw(e) {
        if (!this.isDrawing) return;
        
        const rect = this.canvas.getBoundingClientRect();
        const currentX = e.clientX - rect.left;
        const currentY = e.clientY - rect.top;
        
        this.context.beginPath();
        this.context.moveTo(this.lastX, this.lastY);
        this.context.lineTo(currentX, currentY);
        this.context.strokeStyle = '#000';
        this.context.lineWidth = 2;
        this.context.lineCap = 'round';
        this.context.stroke();
        
        this.lastX = currentX;
        this.lastY = currentY;
    }
    
    stopDrawing() {
        this.isDrawing = false;
    }
    
    handleTouch(e) {
        e.preventDefault();
        const touch = e.touches[0];
        const mouseEvent = new MouseEvent(e.type === 'touchstart' ? 'mousedown' : 
                                        e.type === 'touchmove' ? 'mousemove' : 'mouseup', {
            clientX: touch.clientX,
            clientY: touch.clientY
        });
        this.canvas.dispatchEvent(mouseEvent);
    }
    
    clear() {
        this.context.clearRect(0, 0, this.canvas.width, this.canvas.height);
    }
    
    getDataURL() {
        return this.canvas.toDataURL();
    }
}

// CSRF Token utility
function getCsrfToken() {
    const metaTag = document.querySelector('meta[name="csrf-token"]');
    return metaTag ? metaTag.getAttribute('content') : null;
}

// Export functions for global use
window.FGLServiceManager = {
    SignaturePad: SignaturePad,
    getCsrfToken: getCsrfToken,
    
    // Utility functions
    formatDate: function(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString();
    },
    
    formatDateTime: function(dateTimeString) {
        const date = new Date(dateTimeString);
        return date.toLocaleString();
    },
    
    showAlert: function(message, type = 'info') {
        const alertsContainer = document.getElementById('alerts-container') || document.querySelector('.container');
        const alert = document.createElement('div');
        alert.className = `alert alert-${type} alert-dismissible fade show`;
        alert.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        alertsContainer.insertBefore(alert, alertsContainer.firstChild);
    }
};
