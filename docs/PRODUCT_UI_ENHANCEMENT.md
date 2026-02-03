# Product Management UI Enhancement

## Overview
Enhanced the product management interface to support manual entry of barcodes, product images, and default prices when creating or editing products.

## New Features

### 1. Barcode Field
- **Location**: Product form in Products page
- **Field Name**: `productBarcode`
- **Type**: Text input
- **Purpose**: Manually add barcode to product
- **Integration**: Automatically linked via POST `/api/barcodes` endpoint after product creation

### 2. Product Image URL
- **Location**: Product form in Products page
- **Field Name**: `productImage`
- **Type**: URL input
- **Purpose**: Add product image from external URL (e.g., Open Food Facts)
- **Processing**: 
  - Extracts filename from URL
  - Stores as `picture_file_name` in product data
  - Attempts to upload image binary to Grocy

### 3. Default Price Per Unit
- **Location**: Product form in Products page
- **Field Name**: `defaultPrice`
- **Type**: Number input with step=0.01
- **Purpose**: Set base cost per unit for the product
- **Note**: Currently logged for future integration with Grocy pricing system

## API Endpoints

### POST `/api/barcodes`
Creates a new barcode association with a product.

**Request Body**:
```json
{
  "product_id": 123,
  "barcode": "1234567890123"
}
```

**Response**: 201 Created
```json
{
  "id": 456,
  "product_id": "123",
  "barcode": "1234567890123"
}
```

### GET `/api/products/<product_id>/barcodes`
Retrieves all barcodes associated with a product.

**Response**: 200 OK
```json
[
  {
    "id": 456,
    "product_id": "123",
    "barcode": "1234567890123"
  }
]
```

## UI Implementation

### Form Fields HTML
```html
<!-- Barcode Field -->
<div class="mb-3">
    <label for="productBarcode" class="form-label">Barcode</label>
    <input type="text" class="form-control" id="productBarcode" placeholder="Enter product barcode">
    <div class="form-text">Barcode will be automatically linked to this product</div>
</div>

<!-- Image URL Field -->
<div class="mb-3">
    <label for="productImage" class="form-label">Product Image URL</label>
    <input type="url" class="form-control" id="productImage" placeholder="https://example.com/image.jpg">
    <div class="form-text">Image from Open Food Facts or other source</div>
</div>

<!-- Default Price Field -->
<div class="mb-3">
    <label for="defaultPrice" class="form-label">Default Price Per Unit</label>
    <input type="number" class="form-control" id="defaultPrice" step="0.01" min="0" placeholder="0.00">
    <div class="form-text">Base cost per unit (future feature)</div>
</div>
```

### JavaScript Save Logic
```javascript
function saveProduct() {
    // ... existing product data collection ...
    
    // Get new field values
    const barcodeValue = document.getElementById('productBarcode').value.trim();
    const imageUrl = document.getElementById('productImage').value.trim();
    const priceValue = document.getElementById('defaultPrice').value;
    
    // Add image filename to product data
    if (imageUrl) {
        const urlParts = imageUrl.split('/');
        productData.picture_file_name = urlParts[urlParts.length - 1];
    }
    
    // Log price (for future integration)
    if (priceValue) {
        console.log('Default price:', priceValue);
    }
    
    // Save product first, then add barcode
    const response = await fetch('/api/products', {
        method: 'POST',
        body: JSON.stringify(productData)
    });
    
    if (response.ok && barcodeValue) {
        const product = await response.json();
        
        // Add barcode via separate endpoint
        await fetch('/api/barcodes', {
            method: 'POST',
            body: JSON.stringify({
                product_id: product.created_object_id,
                barcode: barcodeValue
            })
        });
    }
}
```

### JavaScript Load Logic
```javascript
function openEditModal(productId) {
    // ... load product data ...
    
    // Load existing barcodes
    const barcodesResponse = await fetch(`/api/products/${productId}/barcodes`);
    if (barcodesResponse.ok) {
        const barcodes = await barcodesResponse.json();
        if (barcodes.length > 0) {
            document.getElementById('productBarcode').value = barcodes[0].barcode;
        }
    }
    
    // Load image filename
    if (product.picture_file_name) {
        // Display filename info (URL reconstruction not implemented)
        console.log('Product has image:', product.picture_file_name);
    }
}
```

## Integration with Barcode Scanner

These new fields complement the automatic product creation feature:

1. **Automatic Creation** (via barcode scanner):
   - Scans unknown barcode
   - Fetches data from Open Food Facts
   - Auto-creates product with barcode, image, and metadata
   - User sees 🆕 badge on new product

2. **Manual Creation** (via products page):
   - User creates product manually
   - Can add barcode, image URL, and price
   - Barcode automatically linked
   - Image filename stored for future display

## Testing

### Test Barcode Addition
1. Go to Products page
2. Click "Add Product"
3. Enter product details
4. Add barcode: `1234567890123`
5. Add image URL: `https://example.com/product.jpg`
6. Add price: `5.99`
7. Save product
8. Verify barcode is linked in Grocy
9. Verify image filename is stored

### Test Product Editing
1. Open existing product
2. Verify barcode loads if present
3. Add/change barcode
4. Save and verify changes

## Known Limitations

1. **Image Upload**: Image upload to Grocy returns 400 error, but filename is successfully stored
2. **Price Storage**: Price field is logged but not yet stored in Grocy (requires purchase transaction integration)
3. **Multiple Barcodes**: UI currently shows only first barcode when editing
4. **Image Display**: Stored images not yet displayed in product list (future enhancement)

## Future Enhancements

1. Support multiple barcodes per product with add/remove UI
2. Implement price storage via Grocy's price tracking system
3. Display product images in product list and details
4. Add image upload from local file (not just URL)
5. Validate barcode format (EAN-13, UPC-A, etc.)
6. Show barcode preview/validation before saving

## Related Documentation

- [BARCODE_SCANNER.md](BARCODE_SCANNER.md) - Barcode scanning modes and workflows
- [BARCODE_AUTO_CREATE.md](BARCODE_AUTO_CREATE.md) - Automatic product creation from external APIs
- [RAPID_SCAN_MODE.md](RAPID_SCAN_MODE.md) - Rapid scanning implementation details

## Files Modified

- `/templates/products.html` - Added form fields and JavaScript handlers
- `/app/routes.py` - Added `/api/barcodes` endpoints
- `/app/grocy_api.py` - Already has `add_barcode()` method from previous work

## Summary

The product management UI now provides complete manual control over product metadata that complements the automatic product creation feature from barcode scanning. Users can either:

1. **Scan barcodes** to auto-create products with full metadata from Open Food Facts
2. **Manually create** products and add barcodes, images, and pricing information

This gives users flexibility for both rapid scanning workflows and detailed manual product management.
