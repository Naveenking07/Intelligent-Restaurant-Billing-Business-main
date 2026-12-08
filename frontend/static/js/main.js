// Main JavaScript file for Restaurant Billing System
// Common functions and utilities

// Global configuration
const CONFIG = {
    API_BASE_URL: '',
    CURRENCY_SYMBOL: '₹',
    TAX_RATE: 0.18,
    SERVICE_CHARGE_RATE: 0.10
};

// Utility functions
const Utils = {
    // Format currency
    formatCurrency: function(amount) {
        return `${CONFIG.CURRENCY_SYMBOL}${parseFloat(amount).toFixed(2)}`;
    },

    // Format date
    formatDate: function(date) {
        return new Date(date).toLocaleDateString('en-IN', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        });
    },

    // Format time
    formatTime: function(date) {
        return new Date(date).toLocaleTimeString('en-IN', {
            hour: '2-digit',
            minute: '2-digit'
        });
    },

    // Format datetime
    formatDateTime: function(date) {
        return new Date(date).toLocaleString('en-IN', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    },

    // Show loading state
    showLoading: function(element, text = 'Loading...') {
        const originalContent = element.innerHTML;
        element.innerHTML = `<i class="fas fa-spinner fa-spin"></i> ${text}`;
        element.disabled = true;
        return originalContent;
    },

    // Hide loading state
    hideLoading: function(element, originalContent) {
        element.innerHTML = originalContent;
        element.disabled = false;
    },

    // Show notification
    showNotification: function(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <div class="notification-content">
                <span class="notification-message">${message}</span>
                <button class="notification-close">&times;</button>
            </div>
        `;

        // Add to page
        document.body.appendChild(notification);

        // Auto remove after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 5000);

        // Close button handler
        notification.querySelector('.notification-close').addEventListener('click', () => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        });
    },

    // Confirm dialog
    confirm: function(message, callback) {
        if (window.confirm(message)) {
            callback();
        }
    },

    // Debounce function
    debounce: function(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    // API request helper
    apiRequest: async function(url, options = {}) {
        try {
            const response = await fetch(CONFIG.API_BASE_URL + url, {
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers
                },
                ...options
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    }
};

// Chart utilities
const ChartUtils = {
    // Default chart options
    getDefaultOptions: function() {
        return {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top',
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                }
            },
            scales: {
                x: {
                    display: true,
                    grid: {
                        display: false
                    }
                },
                y: {
                    display: true,
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(0,0,0,0.1)'
                    }
                }
            }
        };
    },

    // Color palette
    colors: {
        primary: '#667eea',
        secondary: '#764ba2',
        success: '#4CAF50',
        warning: '#FF9800',
        danger: '#f44336',
        info: '#2196F3'
    },

    // Create line chart
    createLineChart: function(ctx, data, options = {}) {
        return new Chart(ctx, {
            type: 'line',
            data: data,
            options: {
                ...this.getDefaultOptions(),
                ...options
            }
        });
    },

    // Create bar chart
    createBarChart: function(ctx, data, options = {}) {
        return new Chart(ctx, {
            type: 'bar',
            data: data,
            options: {
                ...this.getDefaultOptions(),
                ...options
            }
        });
    },

    // Create pie chart
    createPieChart: function(ctx, data, options = {}) {
        return new Chart(ctx, {
            type: 'pie',
            data: data,
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                    }
                },
                ...options
            }
        });
    }
};

// Data management
const DataManager = {
    // Cache for API responses
    cache: new Map(),

    // Get data with caching
    getData: async function(key, apiUrl, ttl = 300000) { // 5 minutes default TTL
        const cached = this.cache.get(key);
        const now = Date.now();

        if (cached && (now - cached.timestamp) < ttl) {
            return cached.data;
        }

        try {
            const data = await Utils.apiRequest(apiUrl);
            this.cache.set(key, {
                data: data,
                timestamp: now
            });
            return data;
        } catch (error) {
            // Return cached data if available, even if expired
            if (cached) {
                console.warn('Using expired cache due to API error:', error);
                return cached.data;
            }
            throw error;
        }
    },

    // Clear cache
    clearCache: function(key = null) {
        if (key) {
            this.cache.delete(key);
        } else {
            this.cache.clear();
        }
    }
};

// Form validation
const FormValidator = {
    // Validation rules
    rules: {
        required: function(value) {
            return value !== null && value !== undefined && value.toString().trim() !== '';
        },
        email: function(value) {
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            return emailRegex.test(value);
        },
        phone: function(value) {
            const phoneRegex = /^[6-9]\d{9}$/;
            return phoneRegex.test(value.replace(/\s+/g, ''));
        },
        number: function(value) {
            return !isNaN(value) && isFinite(value);
        },
        min: function(value, min) {
            return parseFloat(value) >= parseFloat(min);
        },
        max: function(value, max) {
            return parseFloat(value) <= parseFloat(max);
        }
    },

    // Validate field
    validateField: function(field, rules) {
        const value = field.value;
        const errors = [];

        for (const rule of rules) {
            const [ruleName, ...params] = rule.split(':');
            
            if (!this.rules[ruleName]) {
                console.warn(`Unknown validation rule: ${ruleName}`);
                continue;
            }

            if (!this.rules[ruleName](value, ...params)) {
                errors.push(this.getErrorMessage(ruleName, field.name, params));
            }
        }

        return errors;
    },

    // Get error message
    getErrorMessage: function(rule, fieldName, params) {
        const messages = {
            required: `${fieldName} is required`,
            email: `${fieldName} must be a valid email address`,
            phone: `${fieldName} must be a valid phone number`,
            number: `${fieldName} must be a number`,
            min: `${fieldName} must be at least ${params[0]}`,
            max: `${fieldName} must be at most ${params[0]}`
        };

        return messages[rule] || `${fieldName} is invalid`;
    },

    // Validate form
    validateForm: function(form) {
        const errors = {};
        const fields = form.querySelectorAll('[data-validate]');

        fields.forEach(field => {
            const rules = field.dataset.validate.split('|');
            const fieldErrors = this.validateField(field, rules);
            
            if (fieldErrors.length > 0) {
                errors[field.name] = fieldErrors;
            }
        });

        return errors;
    }
};

// Initialize common functionality
document.addEventListener('DOMContentLoaded', function() {
    // Add active class to current nav item
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });

    // Initialize tooltips if any
    const tooltips = document.querySelectorAll('[data-tooltip]');
    tooltips.forEach(element => {
        element.addEventListener('mouseenter', showTooltip);
        element.addEventListener('mouseleave', hideTooltip);
    });

    // Initialize form validation
    const forms = document.querySelectorAll('form[data-validate]');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const errors = FormValidator.validateForm(form);
            
            if (Object.keys(errors).length > 0) {
                e.preventDefault();
                displayFormErrors(form, errors);
            }
        });
    });
});

// Tooltip functions
function showTooltip(e) {
    const tooltip = document.createElement('div');
    tooltip.className = 'tooltip';
    tooltip.textContent = e.target.dataset.tooltip;
    document.body.appendChild(tooltip);

    const rect = e.target.getBoundingClientRect();
    tooltip.style.left = rect.left + (rect.width / 2) - (tooltip.offsetWidth / 2) + 'px';
    tooltip.style.top = rect.top - tooltip.offsetHeight - 5 + 'px';
}

function hideTooltip() {
    const tooltip = document.querySelector('.tooltip');
    if (tooltip) {
        tooltip.remove();
    }
}

// Display form errors
function displayFormErrors(form, errors) {
    // Clear previous errors
    form.querySelectorAll('.error-message').forEach(el => el.remove());
    form.querySelectorAll('.error').forEach(el => el.classList.remove('error'));

    // Display new errors
    Object.keys(errors).forEach(fieldName => {
        const field = form.querySelector(`[name="${fieldName}"]`);
        if (field) {
            field.classList.add('error');
            
            const errorDiv = document.createElement('div');
            errorDiv.className = 'error-message';
            errorDiv.textContent = errors[fieldName][0]; // Show first error
            
            field.parentNode.appendChild(errorDiv);
        }
    });
}

// Export utilities for use in other scripts
window.Utils = Utils;
window.ChartUtils = ChartUtils;
window.DataManager = DataManager;
window.FormValidator = FormValidator;