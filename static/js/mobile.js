/**
 * Modern Grocy - Mobile View JavaScript
 */

const api = new ModernGrocyAPI();
let products = [];
let selectedProduct = null;

// Initialize
document.addEventListener('DOMContentLoaded', async () => {
    await loadProducts();
    setupEventListeners();
    loadFavorites();
    loadRecentItems();
});

async function loadProducts() {
    try {
        products = await api.getProducts();
    } catch (error) {
        console.error('Failed to load products:', error);
        grocyUtils.showNotification('Failed to load products', 'error');
    }
}

function setupEventListeners() {
    // Search functionality
    const searchInput = document.getElementById('product-search');
    if (searchInput) {
        searchInput.addEventListener('input', grocyUtils.debounce(handleSearch, 300));
    }

    // Barcode button
    const barcodeBtn = document.getElementById('barcode-btn');
    if (barcodeBtn) {
        barcodeBtn.addEventListener('click', handleBarcodeScan);
    }

    // Action buttons
    const addBtn = document.getElementById('add-item-btn');
    if (addBtn) {
        addBtn.addEventListener('click', () => openAddModal());
    }

    const removeBtn = document.getElementById('remove-item-btn');
    if (removeBtn) {
        removeBtn.addEventListener('click', handleRemoveItem);
    }

    // Modal
    const modal = document.getElementById('add-modal');
    const closeBtn = modal?.querySelector('.close');
    if (closeBtn) {
        closeBtn.addEventListener('click', closeModal);
    }

    // Form submission
    const form = document.getElementById('add-form');
    if (form) {
        form.addEventListener('submit', handleAddSubmit);
    }

    // Quantity controls
    document.querySelectorAll('.qty-btn').forEach(btn => {
        btn.addEventListener('click', handleQuantityChange);
    });

    // Bottom navigation
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.addEventListener('click', handleNavigation);
    });
}

function handleSearch(event) {
    const query = event.target.value.toLowerCase();
    const resultsDiv = document.getElementById('search-results');
    
    if (!query) {
        resultsDiv.innerHTML = '';
        return;
    }

    const filtered = products.filter(p => 
        p.name.toLowerCase().includes(query)
    ).slice(0, 5);

    resultsDiv.innerHTML = filtered.map(product => `
        <div class="search-result-item" data-product-id="${product.id}">
            <span>${product.name}</span>
            <button class="btn btn-sm btn-primary" onclick="selectProductForAdd(${product.id})">
                Add
            </button>
        </div>
    `).join('');
}

function selectProductForAdd(productId) {
    selectedProduct = products.find(p => p.id === productId);
    if (selectedProduct) {
        openAddModal();
    }
}

function openAddModal() {
    if (!selectedProduct) {
        grocyUtils.showNotification('Please select a product first', 'error');
        return;
    }

    const modal = document.getElementById('add-modal');
    const productDiv = document.getElementById('selected-product');
    
    document.getElementById('product-id').value = selectedProduct.id;
    productDiv.textContent = selectedProduct.name;
    document.getElementById('quantity').value = 1;
    
    modal.classList.add('active');
    modal.style.display = 'flex';
}

function closeModal() {
    const modal = document.getElementById('add-modal');
    modal.classList.remove('active');
    modal.style.display = 'none';
    selectedProduct = null;
}

async function handleAddSubmit(event) {
    event.preventDefault();
    
    const productId = document.getElementById('product-id').value;
    const quantity = parseFloat(document.getElementById('quantity').value);
    
    try {
        await api.addStock(productId, { amount: quantity });
        grocyUtils.showNotification('Item added successfully!', 'success');
        closeModal();
        loadRecentItems();
    } catch (error) {
        console.error('Failed to add item:', error);
        grocyUtils.showNotification('Failed to add item', 'error');
    }
}

function handleQuantityChange(event) {
    const action = event.target.dataset.action;
    const input = document.getElementById('quantity');
    let value = parseInt(input.value) || 1;
    
    if (action === 'plus') {
        value += 1;
    } else if (action === 'minus' && value > 1) {
        value -= 1;
    }
    
    input.value = value;
}

async function handleBarcodeScan() {
    const barcode = prompt('Enter barcode:');
    if (!barcode) return;
    
    try {
        const product = await api.lookupBarcode(barcode);
        selectedProduct = product;
        openAddModal();
    } catch (error) {
        console.error('Barcode lookup failed:', error);
        grocyUtils.showNotification('Product not found', 'error');
    }
}

async function handleRemoveItem() {
    const productName = prompt('Enter product name to remove:');
    if (!productName) return;
    
    const product = products.find(p => 
        p.name.toLowerCase().includes(productName.toLowerCase())
    );
    
    if (!product) {
        grocyUtils.showNotification('Product not found', 'error');
        return;
    }
    
    const quantity = parseFloat(prompt('Quantity to remove:', '1'));
    if (!quantity) return;
    
    try {
        await api.consumeStock(product.id, { amount: quantity });
        grocyUtils.showNotification('Item removed successfully!', 'success');
        loadRecentItems();
    } catch (error) {
        console.error('Failed to remove item:', error);
        grocyUtils.showNotification('Failed to remove item', 'error');
    }
}

function handleNavigation(event) {
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.classList.add('active');
    
    const view = event.target.dataset.view;
    console.log('Navigate to:', view);
    // Implement view switching logic
}

async function loadFavorites() {
    const grid = document.getElementById('favorites-grid');
    // This would load from user preferences
    const favorites = products.slice(0, 6);
    
    grid.innerHTML = favorites.map(product => `
        <button class="btn btn-primary" onclick="selectProductForAdd(${product.id})">
            ${product.name}
        </button>
    `).join('');
}

async function loadRecentItems() {
    try {
        const stock = await api.getStock();
        const recentDiv = document.getElementById('recent-items');
        
        recentDiv.innerHTML = stock.slice(0, 5).map(item => `
            <div class="item-card">
                <span>${item.product ? item.product.name : 'Unknown'}</span>
                <span class="item-quantity">Qty: ${item.amount || 0}</span>
            </div>
        `).join('');
    } catch (error) {
        console.error('Failed to load recent items:', error);
    }
}

// Expose for inline onclick handlers
window.selectProductForAdd = selectProductForAdd;
