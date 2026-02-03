# Inventory Page

Modern Grocy's Inventory page provides a comprehensive overview of your current stock, including quantities, expiration dates, and item status.

## Features

### 📊 Real-time Inventory Dashboard

**Statistics Overview:**
- **Total Items**: Count of all products in inventory
- **In Stock**: Number of products with available quantity
- **Expiring Soon**: Items that will expire within 5 days
- **Expired**: Items past their best-before date

### 📑 Multiple View Tabs

#### 1. All Items Tab
Shows complete inventory with:
- Product name and description
- Current quantity and unit
- Best-before date
- Expiration status badge
- Quick action buttons (Add/Use)

#### 2. Expiring Soon Tab
Displays items expiring within 5 days:
- Product details
- Days until expiration
- Quick "Use Now" button to consume before waste

#### 3. Expired Tab
Lists items past their best-before date:
- Product details
- Days overdue
- "Discard" button to remove spoiled items

#### 4. Low Stock Tab
Shows products below minimum stock levels:
- Current quantity
- Minimum stock requirement
- Deficit amount
- "Restock" button for quick replenishment

### 🔍 Search and Filter

**Search Bar:**
- Real-time search across product names
- Instant filtering as you type

**Sort Options:**
- **By Name**: Alphabetical ordering
- **By Quantity**: Highest to lowest stock amounts
- **By Expiry Date**: Soonest to expire first

### ⚡ Quick Actions

**Add Stock:**
- Click "Add" button on any product
- Enter quantity to add
- Updates inventory immediately

**Consume/Use Stock:**
- Click "Use" button to consume items
- Specify amount to remove
- Tracks consumption automatically

**Discard Spoiled Items:**
- Special button for expired items
- Marks items as spoiled in Grocy
- Removes from active inventory

## How to Use

### Accessing the Inventory Page

1. Navigate to http://localhost:1050/inventory
2. Or click "📊 Inventory" in the navigation menu

### Viewing Your Stock

1. **Overview**: Check the stat cards at the top for quick insights
2. **Browse**: Scroll through the "All Items" tab to see everything
3. **Filter**: Use tabs to focus on specific categories (expiring, expired, low stock)
4. **Search**: Type in the search box to find specific products

### Managing Stock Levels

**To Add Stock:**
```
1. Find the product in any tab
2. Click the green "+ Add" button
3. Enter the quantity to add
4. Click OK to confirm
5. Inventory updates automatically
```

**To Consume Stock:**
```
1. Locate the product
2. Click the blue "- Use" button
3. Enter amount consumed
4. Confirm the action
```

**To Discard Expired Items:**
```
1. Go to "Expired" tab
2. Find the expired product
3. Click red "Discard" button
4. Confirm you want to mark as spoiled
5. Enter quantity to discard
```

### Monitoring Expiration Dates

**Expiration Status Badges:**
- 🟢 **Good**: More than 5 days until expiration
- 🟠 **Expiring Soon**: 1-5 days until expiration (check "Expiring Soon" tab)
- 🔴 **Expired**: Past best-before date (check "Expired" tab)
- ⚪ **No Expiry**: Product has no expiration date set

**Best Practices:**
1. Check "Expiring Soon" tab daily
2. Use items nearing expiration first (FIFO)
3. Regularly review "Expired" tab and discard spoiled items
4. Monitor "Low Stock" tab for items needing replenishment

### Restocking Low Items

1. Switch to "Low Stock" tab
2. Review items below minimum stock
3. Click "Restock" button on items to replenish
4. Enter quantity to bring back to desired level

## API Endpoints

The inventory page uses these API endpoints:

### Get Current Stock
```
GET /api/inventory/stock
```
Returns all products currently in stock with quantities.

### Get Volatile Stock (Expiring/Expired)
```
GET /api/inventory/volatile
```
Returns items that are expiring soon or already expired.

### Add Stock
```
POST /api/stock/{product_id}/add
Body: {
  "amount": 5,
  "best_before_date": "2026-03-01",
  "price": 3.99
}
```

### Consume Stock
```
POST /api/stock/{product_id}/consume
Body: {
  "amount": 2,
  "spoiled": false
}
```

## Grocy Integration

The inventory page directly integrates with Grocy's stock management system:

- **Stock Data**: Fetched from Grocy's `/stock` endpoint
- **Volatile Data**: Retrieved from `/stock/volatile` for expiration tracking
- **Product Details**: Full product information from Grocy database
- **Real-time Updates**: All actions immediately sync with Grocy

## Responsive Design

The inventory page is fully responsive:

- **Desktop**: Full table layout with all columns visible
- **Tablet**: Optimized layout with adjusted spacing
- **Mobile**: Stacked layout, horizontal scrolling for tables

## Tips and Tricks

1. **Bulk Actions**: Use the search to filter items, then perform actions on multiple similar products
2. **Regular Checks**: Review the dashboard daily to stay on top of expiring items
3. **Set Minimums**: Configure minimum stock levels in Grocy for automatic low-stock alerts
4. **Use Sorting**: Sort by expiry date to prioritize what to use first
5. **Refresh Button**: Click the refresh button to reload data after external changes

## Keyboard Shortcuts

- **Search**: Click anywhere and start typing to focus search box
- **Enter**: Confirm quantity dialogs
- **Escape**: Cancel dialogs

## Troubleshooting

**Empty Inventory:**
- Check that products exist in Grocy
- Verify API connection to Grocy instance
- Ensure products have been added to stock (not just created)

**Missing Expiration Dates:**
- Products without best-before dates show "No expiry"
- Set best-before days in product settings
- Add best-before date when adding stock

**Incorrect Quantities:**
- Verify stock has been properly added in Grocy
- Check that consumption actions are recording correctly
- Use Grocy's admin interface to audit stock entries

**Low Stock Not Showing:**
- Ensure minimum stock amounts are set for products
- Products with min_stock_amount = 0 won't appear in low stock tab

## Future Enhancements

Planned features for the inventory page:

- [ ] Barcode scanning integration for quick stock actions
- [ ] Batch operations (select multiple items for bulk actions)
- [ ] Export inventory to CSV/PDF
- [ ] Stock value calculations (total inventory worth)
- [ ] Stock movement history and trends
- [ ] Location-based inventory filtering
- [ ] Mobile camera integration for visual inventory checks
- [ ] Shopping list generation from low stock items
- [ ] Expiration notifications (email/push)
- [ ] Waste tracking and reports

## Related Documentation

- [README.md](../README.md) - Main project documentation
- [PRODUCT_MANAGEMENT.md](PRODUCT_MANAGEMENT.md) - Product management guide
- [BARCODE_SCANNER.md](BARCODE_SCANNER.md) - Barcode scanning features
- [API.md](API.md) - Complete API documentation

## Access

**URL**: http://localhost:1050/inventory

**Navigation**: Click "📊 Inventory" in the header menu from any page.
