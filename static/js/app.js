/**
 * Modern Grocy - Core JavaScript Module
 * Shared functionality across all views
 */

class ModernGrocyAPI {
    constructor() {
        this.baseUrl = '/api';
    }

    async request(endpoint, options = {}) {
        const response = await fetch(`${this.baseUrl}${endpoint}`, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Request failed');
        }

        return response.json();
    }

    // Products
    async getProducts() {
        return this.request('/products');
    }

    async getProduct(id) {
        return this.request(`/products/${id}`);
    }

    async createProduct(data) {
        return this.request('/products', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    // Stock
    async getStock() {
        return this.request('/stock');
    }

    async addStock(productId, data) {
        return this.request(`/stock/${productId}/add`, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    async consumeStock(productId, data) {
        return this.request(`/stock/${productId}/consume`, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    // Barcode
    async lookupBarcode(barcode) {
        return this.request(`/barcode/${barcode}`);
    }

    // Shopping List
    async getShoppingList() {
        return this.request('/shopping-list');
    }

    async addToShoppingList(data) {
        return this.request('/shopping-list/add', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    // Locations
    async getLocations() {
        return this.request('/locations');
    }

    // Categories
    async getCategories() {
        return this.request('/categories');
    }
}

// Utility functions
const utils = {
    debounce(func, wait) {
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

    formatDate(date) {
        if (!date) return '';
        const d = new Date(date);
        return d.toISOString().split('T')[0];
    },

    showNotification(message, type = 'success') {
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.textContent = message;
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 1rem 1.5rem;
            background-color: ${type === 'success' ? '#4CAF50' : '#f44336'};
            color: white;
            border-radius: 8px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.15);
            z-index: 10000;
            animation: slideInRight 0.3s ease;
        `;

        document.body.appendChild(notification);

        setTimeout(() => {
            notification.style.animation = 'slideOutRight 0.3s ease';
            setTimeout(() => notification.remove(), 300);
        }, 3000);
    },

    showLoading(element) {
        element.innerHTML = '<div class="loading"></div>';
        element.disabled = true;
    },

    hideLoading(element, originalContent) {
        element.innerHTML = originalContent;
        element.disabled = false;
    }
};

// Check connection status
async function checkConnectionStatus() {
    try {
        const response = await fetch('/health');
        const data = await response.json();
        const indicator = document.getElementById('connection-status');
        
        if (indicator) {
            indicator.style.backgroundColor = data.grocy_connected ? '#4CAF50' : '#f44336';
            indicator.title = data.grocy_connected ? 'Connected to Grocy' : 'Grocy connection error';
        }
    } catch (error) {
        console.error('Health check failed:', error);
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    checkConnectionStatus();
    setInterval(checkConnectionStatus, 60000); // Check every minute
});

// Export for use in other modules
window.ModernGrocyAPI = ModernGrocyAPI;
window.grocyUtils = utils;
