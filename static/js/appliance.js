/**
 * Modern Grocy - Appliance View JavaScript
 * Simplified interface for smart fridge displays
 */

const api = new ModernGrocyAPI();
let products = [];
let selectedProduct = null;
let quantity = 1;
let idleTimer = null;
const IDLE_TIMEOUT = 30000; // 30 seconds

// Initialize
document.addEventListener('DOMContentLoaded', async () => {
    await loadProducts();
    setupEventListeners();
    updateTime();
    updateStatus();
    resetIdleTimer();
});

async function loadProducts() {
    try {
        products = await api.getProducts();
    } catch (error) {
        console.error('Failed to load products:', error);
    }
}

function setupEventListeners() {
    // Primary action buttons
    document.getElementById('quick-add-btn')?.addEventListener('click', openAddModal);
    document.getElementById('remove-item-btn')?.addEventListener('click', openRemoveModal);
    document.getElementById('view-stock-btn')?.addEventListener('click', viewStock);
    document.getElementById('shopping-list-btn')?.addEventListener('click', viewShoppingList);

    // Add modal
    document.getElementById('product-search')?.addEventListener('input', 
        grocyUtils.debounce(handleProductSearch, 300));
    document.getElementById('cancel-btn')?.addEventListener('click', closeAddModal);
    document.getElementById('confirm-add-btn')?.addEventListener('click', confirmAdd);

    // Remove modal
    document.getElementById('remove-product-search')?.addEventListener('input', 
        grocyUtils.debounce(handleRemoveProductSearch, 300));
    document.getElementById('remove-cancel-btn')?.addEventListener('click', closeRemoveModal);
    document.getElementById('confirm-remove-btn')?.addEventListener('click', confirmRemove);

    // Quantity controls for add modal
    document.querySelectorAll('#add-modal .qty-btn-large').forEach(btn => {
        btn.addEventListener('click', (e) => handleQuantityChange(e, 'add'));
    });

    // Quantity controls for remove modal
    document.querySelectorAll('#remove-modal .qty-btn-large').forEach(btn => {
        btn.addEventListener('click', (e) => handleQuantityChange(e, 'remove'));
    });

    // Reset idle timer on any interaction
    document.addEventListener('click', resetIdleTimer);
    document.addEventListener('keypress', resetIdleTimer);
}

function updateTime() {
    const timeEl = document.getElementById('current-time');
    if (timeEl) {
        const now = new Date();
        timeEl.textContent = now.toLocaleTimeString('en-US', { 
            hour: '2-digit', 
            minute: '2-digit' 
        });
    }
    setTimeout(updateTime, 1000);
}

async function updateStatus() {
    try {
        const stock = await api.getStock();
        
        // Count low stock items (arbitrary threshold)
        const lowStock = stock.filter(item => (item.amount || 0) < 5).length;
        document.getElementById('low-stock-count').textContent = lowStock;

        // Count expiring items (within 7 days)
        const now = new Date();
        const weekFromNow = new Date(now.getTime() + 7 * 24 * 60 * 60 * 1000);
        const expiring = stock.filter(item => {
            if (!item.best_before_date) return false;
            const expiryDate = new Date(item.best_before_date);
            return expiryDate <= weekFromNow && expiryDate > now;
        }).length;
        document.getElementById('expiring-count').textContent = expiring;
    } catch (error) {
        console.error('Failed to update status:', error);
    }

    setTimeout(updateStatus, 60000); // Update every minute
}

function openAddModal() {
    const modal = document.getElementById('add-modal');
    modal.classList.add('active');
    modal.style.display = 'flex';
    document.getElementById('product-search').focus();
    resetIdleTimer();
}

function closeAddModal() {
    const modal = document.getElementById('add-modal');
    modal.classList.remove('active');
    modal.style.display = 'none';
    selectedProduct = null;
    quantity = 1;
    document.getElementById('product-list').innerHTML = '';
    document.getElementById('selected-area').style.display = 'none';
    document.getElementById('product-search').value = '';
}

function openRemoveModal() {
    const modal = document.getElementById('remove-modal');
    modal.classList.add('active');
    modal.style.display = 'flex';
    document.getElementById('remove-product-search').focus();
    resetIdleTimer();
}

function closeRemoveModal() {
    const modal = document.getElementById('remove-modal');
    modal.classList.remove('active');
    modal.style.display = 'none';
    selectedProduct = null;
    quantity = 1;
    document.getElementById('remove-product-list').innerHTML = '';
    document.getElementById('remove-selected-area').style.display = 'none';
    document.getElementById('remove-product-search').value = '';
}

function handleProductSearch(event) {
    const query = event.target.value.toLowerCase();
    const listDiv = document.getElementById('product-list');
    
    if (!query) {
        listDiv.innerHTML = '';
        return;
    }

    const filtered = products.filter(p => 
        p.name.toLowerCase().includes(query)
    ).slice(0, 8);

    listDiv.innerHTML = filtered.map(product => `
        <div class="product-item" onclick="selectProduct(${product.id}, 'add')">
            <span style="font-size: 1.5rem;">${product.name}</span>
        </div>
    `).join('');
}

function handleRemoveProductSearch(event) {
    const query = event.target.value.toLowerCase();
    const listDiv = document.getElementById('remove-product-list');
    
    if (!query) {
        listDiv.innerHTML = '';
        return;
    }

    const filtered = products.filter(p => 
        p.name.toLowerCase().includes(query)
    ).slice(0, 8);

    listDiv.innerHTML = filtered.map(product => `
        <div class="product-item" onclick="selectProduct(${product.id}, 'remove')">
            <span style="font-size: 1.5rem;">${product.name}</span>
        </div>
    `).join('');
}

function selectProduct(productId, mode) {
    selectedProduct = products.find(p => p.id === productId);
    quantity = 1;
    
    if (mode === 'add') {
        document.getElementById('product-list').innerHTML = '';
        document.getElementById('selected-name').textContent = selectedProduct.name;
        document.getElementById('quantity-display').textContent = quantity;
        document.getElementById('selected-area').style.display = 'block';
    } else {
        document.getElementById('remove-product-list').innerHTML = '';
        document.getElementById('remove-selected-name').textContent = selectedProduct.name;
        document.getElementById('remove-quantity-display').textContent = quantity;
        document.getElementById('remove-selected-area').style.display = 'block';
    }
}

function handleQuantityChange(event, mode) {
    const action = event.target.dataset.action;
    
    if (action === 'plus') {
        quantity += 1;
    } else if (action === 'minus' && quantity > 1) {
        quantity -= 1;
    }
    
    const displayId = mode === 'add' ? 'quantity-display' : 'remove-quantity-display';
    document.getElementById(displayId).textContent = quantity;
}

async function confirmAdd() {
    if (!selectedProduct) return;
    
    const btn = document.getElementById('confirm-add-btn');
    const originalText = btn.textContent;
    btn.textContent = 'Adding...';
    btn.disabled = true;
    
    try {
        await api.addStock(selectedProduct.id, { amount: quantity });
        showSuccessMessage(`Added ${quantity} ${selectedProduct.name}`);
        closeAddModal();
        updateStatus();
    } catch (error) {
        console.error('Failed to add item:', error);
        showErrorMessage('Failed to add item');
    } finally {
        btn.textContent = originalText;
        btn.disabled = false;
    }
}

async function confirmRemove() {
    if (!selectedProduct) return;
    
    const btn = document.getElementById('confirm-remove-btn');
    const originalText = btn.textContent;
    btn.textContent = 'Removing...';
    btn.disabled = true;
    
    try {
        await api.consumeStock(selectedProduct.id, { amount: quantity });
        showSuccessMessage(`Used ${quantity} ${selectedProduct.name}`);
        closeRemoveModal();
        updateStatus();
    } catch (error) {
        console.error('Failed to remove item:', error);
        showErrorMessage('Failed to remove item');
    } finally {
        btn.textContent = originalText;
        btn.disabled = false;
    }
}

function viewStock() {
    alert('Stock view - Coming soon!');
    // Implement stock viewing functionality
}

function viewShoppingList() {
    alert('Shopping list view - Coming soon!');
    // Implement shopping list viewing functionality
}

function showSuccessMessage(message) {
    const overlay = document.createElement('div');
    overlay.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background-color: rgba(76, 175, 80, 0.95);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 10000;
        animation: fadeIn 0.3s;
    `;
    overlay.innerHTML = `
        <div style="text-align: center; color: white;">
            <div style="font-size: 6rem; margin-bottom: 1rem;">✓</div>
            <div style="font-size: 2rem;">${message}</div>
        </div>
    `;
    
    document.body.appendChild(overlay);
    setTimeout(() => overlay.remove(), 2000);
}

function showErrorMessage(message) {
    const overlay = document.createElement('div');
    overlay.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background-color: rgba(244, 67, 54, 0.95);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 10000;
        animation: fadeIn 0.3s;
    `;
    overlay.innerHTML = `
        <div style="text-align: center; color: white;">
            <div style="font-size: 6rem; margin-bottom: 1rem;">✗</div>
            <div style="font-size: 2rem;">${message}</div>
        </div>
    `;
    
    document.body.appendChild(overlay);
    setTimeout(() => overlay.remove(), 2000);
}

function resetIdleTimer() {
    clearTimeout(idleTimer);
    const overlay = document.getElementById('idle-overlay');
    if (overlay) overlay.style.display = 'none';
    
    idleTimer = setTimeout(() => {
        // Close any open modals
        closeAddModal();
        closeRemoveModal();
        
        // Show timeout message
        const overlay = document.getElementById('idle-overlay');
        if (overlay) {
            overlay.style.display = 'flex';
            setTimeout(() => overlay.style.display = 'none', 3000);
        }
    }, IDLE_TIMEOUT);
}

// Expose functions for inline onclick handlers
window.selectProduct = selectProduct;
