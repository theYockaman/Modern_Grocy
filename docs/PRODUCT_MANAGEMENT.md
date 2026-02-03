# Product Management - Modern Grocy

## Overview

The Product Management page provides a comprehensive CRUD (Create, Read, Update, Delete) interface for managing products in your Grocy inventory. This feature integrates seamlessly with the Grocy API to provide full product lifecycle management.

## Features

### ✨ Key Capabilities

- **Create Products**: Add new products with detailed information
- **View Products**: Browse all products in a responsive grid layout
- **Edit Products**: Update product information on the fly
- **Delete Products**: Remove products with confirmation
- **Search Products**: Real-time search filtering by name or description
- **Responsive Design**: Works on all devices (mobile, tablet, desktop)

### 📋 Product Fields

#### Required Fields
- **Product Name**: The name of the product
- **Default Location**: Where the product is stored (e.g., Fridge, Pantry)
- **Quantity Unit**: The unit of measurement (e.g., Pieces, Packs)

#### Optional Fields
- **Description**: Additional details about the product
- **Min Stock Amount**: Minimum quantity before restocking alert
- **Best Before Days**: Default shelf life in days
- **Product Group**: Category for organizing products

## Access

### URLs
- **Web Interface**: http://localhost:1050/products
- **Production**: Replace localhost with your server address

### Navigation
- **From Home**: Click "📦 Products" in the header
- **Mobile**: Tap "📋 Products" in the bottom navigation
- **Desktop**: Click "📦 Product Manager" in the sidebar
- **Tablet**: Use the navigation bar at the top
- **Appliance**: Tap the "📦 Products" button

## Usage Guide

### Creating a Product

1. **Open the Product Page**
   - Navigate to http://localhost:1050/products
   
2. **Click "➕ Add New Product"**
   - Modal form opens with all fields

3. **Fill Required Fields**
   ```
   Product Name: Milk
   Default Location: Fridge
   Quantity Unit: Pieces
   ```

4. **Add Optional Details** (recommended)
   ```
   Description: Whole milk, 2% fat
   Min Stock Amount: 2
   Best Before Days: 7
   ```

5. **Click "Save Product"**
   - Product appears in the grid
   - Success message confirms creation

### Editing a Product

1. **Locate Product**
   - Scroll through the grid or use search

2. **Click "✏️ Edit"**
   - Modal opens with current values

3. **Update Fields**
   - Modify any field as needed

4. **Click "Update Product"**
   - Changes are saved
   - Product card refreshes

### Deleting a Product

1. **Find Product to Delete**

2. **Click "🗑️ Delete"**
   - Confirmation modal appears

3. **Confirm Deletion**
   - Click "Delete Product"
   - Product is removed from list

### Searching Products

1. **Use Search Bar**
   - Type in the search field at the top

2. **Real-time Filtering**
   - Products filter as you type
   - Searches name and description

3. **Clear Search**
   - Delete search text to show all products

## API Endpoints

### Get All Products
```bash
GET /api/products

# Example
curl http://localhost:1050/api/products
```

### Get Single Product
```bash
GET /api/products/{id}

# Example
curl http://localhost:1050/api/products/2
```

### Create Product
```bash
POST /api/products
Content-Type: application/json

# Example
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Milk",
    "description": "Whole milk",
    "location_id": 2,
    "qu_id_stock": 2,
    "qu_id_purchase": 2,
    "min_stock_amount": 2,
    "default_best_before_days": 7
  }' \
  http://localhost:1050/api/products
```

**Response:**
```json
{
  "created_object_id": "3"
}
```

### Update Product
```bash
PUT /api/products/{id}
Content-Type: application/json

# Example
curl -X PUT \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Updated Milk",
    "description": "2% milk",
    "location_id": 2,
    "qu_id_stock": 2,
    "qu_id_purchase": 2,
    "min_stock_amount": 3
  }' \
  http://localhost:1050/api/products/3
```

### Delete Product
```bash
DELETE /api/products/{id}

# Example
curl -X DELETE http://localhost:1050/api/products/3
```

**Response:**
```json
{
  "message": "Product deleted successfully"
}
```

## Reference Data Endpoints

### Get Locations
```bash
GET /api/locations

# Example
curl http://localhost:1050/api/locations
```

### Get Quantity Units
```bash
GET /api/quantity-units

# Example
curl http://localhost:1050/api/quantity-units
```

### Get Product Groups
```bash
GET /api/product-groups

# Example
curl http://localhost:1050/api/product-groups
```

## Integration with Grocy

The Product Management page integrates directly with Grocy's REST API:

### Data Flow
```
User Input → Modern Grocy API → Grocy API → Database
```

### Field Mapping

| Modern Grocy Field | Grocy API Field | Type | Required |
|-------------------|----------------|------|----------|
| Product Name | `name` | string | ✅ |
| Description | `description` | string | ❌ |
| Default Location | `location_id` | integer | ✅ |
| Quantity Unit | `qu_id_stock` | integer | ✅ |
| Quantity Unit (Purchase) | `qu_id_purchase` | integer | ✅ |
| Min Stock Amount | `min_stock_amount` | number | ❌ |
| Best Before Days | `default_best_before_days` | integer | ❌ |
| Product Group | `product_group_id` | integer | ❌ |

## Technical Details

### Frontend Stack
- **HTML/CSS**: Responsive grid layout with CSS variables
- **JavaScript**: Vanilla JS with async/await
- **Modals**: Native modal implementation
- **Forms**: HTML5 validation

### Backend Stack
- **Framework**: Flask 3.0
- **API Wrapper**: Custom Grocy API client
- **HTTP Client**: Requests library
- **Response Format**: JSON

### Architecture

```
templates/products.html
├── CSS (inline styling)
├── HTML Structure
│   ├── Product Grid
│   ├── Create/Edit Modal
│   └── Delete Confirmation Modal
└── JavaScript
    ├── API Client Functions
    ├── CRUD Operations
    ├── Search Filtering
    └── Event Handlers

app/routes.py
├── /products (page route)
├── /api/products (GET, POST)
├── /api/products/<id> (GET, PUT, DELETE)
├── /api/locations (GET)
├── /api/quantity-units (GET)
└── /api/product-groups (GET)
```

## Responsive Design

### Mobile (< 768px)
- Single column grid
- Full-width cards
- Bottom sheet modals
- Touch-optimized buttons

### Tablet (768px - 1024px)
- Two column grid
- Medium-sized cards
- Centered modals

### Desktop (> 1024px)
- Three+ column grid
- Compact cards
- Sidebar navigation
- Keyboard shortcuts

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl/Cmd + K` | Focus search |
| `Escape` | Close modals |
| `Enter` | Submit forms |

## Error Handling

### Common Errors

**Missing Required Fields**
```
Error: Please fill in all required fields
Solution: Ensure Name, Location, and Unit are provided
```

**Product Not Found**
```
Error: Product not found (404)
Solution: Verify product ID exists
```

**API Connection Error**
```
Error: Failed to connect to Grocy
Solution: Check Grocy is running at http://localhost:9283
```

**Invalid Data**
```
Error: SQLSTATE constraint violation
Solution: Verify all field types and constraints
```

## Testing

### Manual Testing
1. Navigate to http://localhost:1050/products
2. Create a test product
3. Edit the product
4. Search for the product
5. Delete the product

### Automated Tests
```bash
# Run product management tests
docker-compose exec modern-grocy pytest tests/test_product_management.py -v

# Run specific test class
docker-compose exec modern-grocy pytest tests/test_product_management.py::TestProductCRUD -v
```

## Performance

### Optimization Features
- **Lazy Loading**: Products load on demand
- **Search Debouncing**: Reduces API calls during typing
- **Batch Operations**: Multiple reference data loaded in parallel
- **Caching**: Browser caches static assets

### Load Times
- Initial Page Load: < 1s
- Product List Load: < 500ms
- Create/Update: < 300ms
- Search Filter: Real-time (< 50ms)

## Security

### Input Validation
- HTML5 form validation
- Server-side validation
- XSS prevention (escapeHtml)
- SQL injection protection (Grocy API handles)

### Authentication
- Grocy API key required
- Configured via environment variables
- Not exposed to frontend

## Future Enhancements

### Planned Features
- [ ] Bulk import from CSV
- [ ] Product images upload
- [ ] Barcode generation
- [ ] Advanced filtering (by location, group)
- [ ] Export to Excel/PDF
- [ ] Product templates
- [ ] Drag-and-drop reordering
- [ ] Product history/audit log

## Troubleshooting

### Products Not Loading
1. Check Grocy is running: `curl http://localhost:9283/api/system/info`
2. Verify API key in `.env` file
3. Check browser console for errors
4. Restart Modern Grocy: `docker-compose restart modern-grocy`

### Create/Update Failing
1. Verify all required fields are filled
2. Check location_id exists in Grocy
3. Verify quantity unit ID is valid
4. Review browser network tab for error details

### Delete Not Working
1. Ensure product has no stock entries
2. Check product is not used in recipes
3. Verify product ID exists

## Related Documentation

- [QUICKSTART.md](QUICKSTART.md) - Getting started guide
- [API.md](API.md) - Complete API reference
- [DEPLOYMENT.md](DEPLOYMENT.md) - Deployment instructions
- [README.md](README.md) - Project overview

## Support

For issues or questions:
1. Check the logs: `docker-compose logs modern-grocy`
2. Review Grocy logs: `docker-compose logs grocy`
3. Open an issue on GitHub
4. Check Grocy API documentation

## License

This feature is part of Modern Grocy and follows the same license as the main project.
