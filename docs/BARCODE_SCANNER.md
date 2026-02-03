# Barcode Scanner - Modern Grocy

## Overview

The Barcode Scanner provides a fast, intuitive interface for managing inventory through barcode scanning. Simply scan or enter a barcode to quickly consume, open, or add products to your stock.

## Features

### ✨ Key Capabilities

- **Automatic Product Creation**: Unknown barcodes auto-create products using Open Food Facts database
- **Rapid Scan Modes**: Manual mode or auto-trigger actions (consume/open/add) immediately after scan
- **Quick Barcode Lookup**: Instant product information retrieval
- **Three Actions**: Consume, Open, or Add products to stock
- **Real-time Feedback**: Immediate confirmation of actions
- **Scan History**: View recent scans with timestamps
- **Quantity Control**: Adjust quantities before performing actions
- **Auto-focus Input**: Always ready for the next scan
- **Responsive Design**: Works on mobile, tablet, and desktop
- **Keyboard Friendly**: Optimized for barcode scanners
- **Persistent Settings**: Scanner mode saved between sessions

## Access

### URLs
- **Web Interface**: http://localhost:1050/barcode
- **Production**: Replace localhost with your server address

### Navigation
- **From Home**: Click "📷 Scanner" in the header
- **Mobile**: Tap "📷 Scan" in the bottom navigation
- **Desktop**: Click "📷 Barcode Scanner" in the sidebar
- **Tablet**: Use the navigation bar at the top
- **Appliance**: Tap the "📷 Scanner" button

## Usage Guide

### Scan Modes

The scanner supports **four different modes** to optimize your workflow:

#### 🟦 Manual Mode (Default)
- **How it works**: Scan barcode → Review product → Click action button
- **Best for**: Careful inventory management, occasional scanning
- **Steps**:
  1. Scan or enter barcode
  2. Review product information
  3. Adjust quantity if needed
  4. Click Consume, Open, or Add button

#### 🔴 Auto-Consume Mode
- **How it works**: Scan barcode → **Automatically consumes** → Ready for next scan
- **Best for**: Rapid checkout, consuming multiple items quickly
- **Use case**: Taking items from pantry, checking out groceries
- **Speed**: Processes in ~0.8 seconds per scan

#### 🟠 Auto-Open Mode
- **How it works**: Scan barcode → **Automatically marks as opened** → Ready for next scan
- **Best for**: Opening multiple packages at once
- **Use case**: Unpacking groceries, opening sealed items
- **Speed**: Processes in ~0.8 seconds per scan

#### 🟢 Auto-Add Mode
- **How it works**: Scan barcode → **Automatically adds to stock** → Ready for next scan
- **Best for**: Receiving shipments, stocking shelves rapidly
- **Use case**: Adding new purchases, restocking inventory
- **Speed**: Processes in ~0.8 seconds per scan

#### Switching Modes
1. Click one of the four mode buttons at the top of the scanner
2. The active mode is highlighted with a colored gradient
3. Mode indicator shows current status
4. Your selection is saved and persists across sessions

### Scanning a Barcode

1. **Navigate to Scanner Page**
   - Go to http://localhost:1050/barcode
   
2. **Enter or Scan Barcode**
   - The input field is automatically focused
   - Use a barcode scanner (enters barcode + presses Enter)
   - Or manually type the barcode and press Enter

3. **View Product Information**
   - Product details appear immediately
   - Shows: Name, Current Stock, Location, Min Stock, Unit
   - Action buttons become enabled

4. **Choose an Action**
   - **Consume**: Remove from stock (item used/eaten)
   - **Open**: Mark as opened (for tracking opened products)
   - **Add**: Add to stock (new purchase)

5. **Adjust Quantity** (optional)
   - Use +/- buttons or type a number
   - Default is 1

6. **Execute Action**
   - Click the desired action button
   - Success message appears
   - Entry added to scan history
   - Input clears for next scan

### Automatic Product Creation

**What happens when you scan an unknown barcode?**

Modern Grocy automatically creates new products when scanning barcodes that don't exist in your inventory:

1. **Barcode Not Found**: If the barcode isn't in Grocy, the system checks Open Food Facts
2. **External Lookup**: Queries Open Food Facts database for product information
3. **Auto-Create**: Creates new product in Grocy with fetched data (name, brand, description)
4. **Link Barcode**: Associates the barcode with the new product
5. **Ready to Use**: Product immediately available for consume/open/add actions

**Visual Indicator**: Auto-created products show a 🆕 badge and success message:
- "✨ New product created from Open Food Facts: [Brand] [Product Name]"

**What data is imported:**
- Product name (with brand if available)
- Description (categories, quantity info)
- Default settings (location, minimum stock, quantity units)

**In Auto-Add Mode**: New products automatically get initial stock added

**Examples:**
- Scan `3017620422003` → Creates "Nutella" from Open Food Facts
- Scan `737628064502` → Creates product with full name and brand
- Scan unknown code → Falls back to "Product [barcode]" if not found externally

**Benefits:**
- No manual product entry required
- Accurate product names from global database
- Instant inventory setup
- Seamless workflow - just keep scanning

### Adding Barcodes to Products

#### Consume Product
**Use when**: You use or consume the product
- Reduces stock by the specified amount
- Records consumption in Grocy
- Updates stock levels immediately
- Example: Eating an apple, drinking milk

#### Open Product
**Use when**: You open a package but don't consume it entirely
- Marks product as "opened" in Grocy
- Useful for tracking freshness after opening
- Grocy can track different expiry for opened items
- Example: Opening a milk carton, unwrapping cheese

#### Add to Stock
**Use when**: You purchase or receive new items
- Increases stock by the specified amount
- Records the purchase date
- Updates inventory levels
- Example: Bringing groceries home from the store

## Barcode Setup

### Adding Barcodes to Products

Barcodes must be associated with products before scanning works.

#### Via Grocy API
```bash
curl -X POST \
  -H "GROCY-API-KEY: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "barcode": "1234567890",
    "product_id": 2
  }' \
  http://localhost:9283/api/objects/product_barcodes
```

#### Via Grocy Web Interface
1. Open Grocy at http://localhost:9283
2. Navigate to Products
3. Edit the product
4. Add barcode in the barcode field
5. Save

### Testing Barcodes

**Example test barcodes already configured:**
- `1234567890` → Updated Product (ID: 2)
- `8901234567890` → Organic Apples (ID: 3)
- `5901234567890` → Whole Milk (ID: 4)

## API Endpoints

### Lookup Barcode
```bash
GET /api/barcode/{barcode}

# Example
curl http://localhost:1050/api/barcode/1234567890
```

**Response:**
```json
{
  "product": {
    "id": 2,
    "name": "Updated Product",
    "location_id": 2,
    "min_stock_amount": 5,
    ...
  },
  "stock_amount": 4,
  "quantity_unit_stock": {
    "name": "Pieces"
  },
  ...
}
```

### Consume Product
```bash
POST /api/stock/{product_id}/consume
Content-Type: application/json

# Example
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"amount": 1, "spoiled": false}' \
  http://localhost:1050/api/stock/2/consume
```

**Request Body:**
```json
{
  "amount": 1.0,
  "spoiled": false
}
```

### Open Product
```bash
POST /api/stock/{product_id}/open
Content-Type: application/json

# Example
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"amount": 1}' \
  http://localhost:1050/api/stock/2/open
```

**Request Body:**
```json
{
  "amount": 1.0
}
```

### Add to Stock
```bash
POST /api/stock/{product_id}/add
Content-Type: application/json

# Example
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"amount": 5}' \
  http://localhost:1050/api/stock/2/add
```

**Request Body:**
```json
{
  "amount": 5.0,
  "best_before_date": "2999-12-31"  // Optional
}
```

## Scan History

### Features
- **Automatic Tracking**: All scans are recorded
- **Local Storage**: History persists across sessions
- **Recent Scans**: Last 20 scans displayed
- **Action Type**: Shows consume/open/add
- **Timestamps**: Records time of each scan
- **Product Details**: Shows product name and barcode

### Managing History
- **View**: Scroll through recent scans list
- **Clear**: Click "Clear History" button
- **Automatic Cleanup**: Only keeps last 20 entries

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| Any key | Focus barcode input |
| Enter | Submit barcode |
| +/- buttons | Adjust quantity |

## Barcode Scanner Hardware

### Compatible Devices
- **USB Barcode Scanners**: Plug-and-play, acts as keyboard
- **Bluetooth Scanners**: Pairs like Bluetooth keyboard
- **Phone/Tablet Camera**: Manual entry or camera-based apps
- **Dedicated Terminals**: Works with any keyboard-emulating scanner

### Recommended Setup
1. **USB Scanner**: Best for desktop/workstation
2. **Bluetooth Scanner**: Best for mobile/warehouse
3. **Camera Scanner**: Use phone camera apps if no scanner available

### Scanner Configuration
Most barcode scanners work out-of-the-box:
1. Plug in or pair the scanner
2. Open the barcode scanner page
3. Scan - the input auto-focuses
4. Scanner enters barcode + presses Enter automatically

## Workflows

### 🚀 Rapid Scanning Workflows

#### Receiving Shipment (Auto-Add Mode)
1. Switch to **🟢 Auto-Add Mode**
2. Set quantity to match shipment (e.g., 5 if buying 5 units)
3. Scan each barcode rapidly
4. Each scan automatically adds to stock in ~0.8 seconds
5. No need to click buttons between scans
6. **Speed**: 70-80 items per minute

#### Daily Consumption (Auto-Consume Mode)
1. Switch to **🔴 Auto-Consume Mode**
2. As you use items, scan each one
3. Each scan automatically removes from stock
4. Input auto-focuses for next scan
5. Check history to verify all consumptions
6. **Speed**: 70-80 items per minute

#### Opening Packages (Auto-Open Mode)
1. Switch to **🟠 Auto-Open Mode**
2. Scan each package as you open it
3. Grocy tracks opened date for freshness
4. Rapid fire scanning supported
5. **Speed**: 70-80 items per minute

#### Mixed Inventory Work (Manual Mode)
1. Stay in **🟦 Manual Mode**
2. Scan barcode
3. Review product details
4. Choose appropriate action
5. Adjust quantity if needed
6. Click action button
7. **Speed**: 15-20 items per minute (more control)

### Grocery Shopping Return Workflow
1. Scan each item as you unpack groceries
2. Click "Add to Stock" for each item
3. Quantity defaults to 1, adjust if buying multiples
4. History shows all items added
5. **Tip**: Use Auto-Add mode for faster processing

### Daily Consumption Workflow
1. When you use an item, grab your scanner
2. Scan the barcode
3. Click "Consume"
4. **Tip**: Use Auto-Consume mode if consuming multiple items
4. Stock automatically updates

### Kitchen Organization Workflow
1. When opening a new package
2. Scan the barcode
3. Click "Open"
4. Grocy tracks opened date for freshness

## Technical Details

### Frontend
- **HTML/CSS**: Responsive design with gradient buttons
- **JavaScript**: Vanilla JS with localStorage
- **Real-time Updates**: Immediate feedback
- **Auto-focus**: Always ready for next scan

### Backend
- **Flask Routes**: RESTful API endpoints
- **Grocy Integration**: Direct API calls
- **Error Handling**: Graceful failure messages

### Data Flow
```
Barcode Scanner
    ↓
Modern Grocy API
    ↓
Grocy API
    ↓
Database Update
    ↓
Success Feedback
```

## Troubleshooting

### Barcode Not Found
**Issue**: "Product not found for barcode: XXXXXX"

**Solutions:**
1. Verify barcode is added to a product in Grocy
2. Check barcode format (no spaces or special characters)
3. Ensure product exists and is active
4. Try scanning again

### Scanner Not Working
**Issue**: Scanner doesn't enter barcode

**Solutions:**
1. Check scanner is powered on
2. Verify USB/Bluetooth connection
3. Test scanner in a text editor (should type numbers)
4. Ensure page input field is focused
5. Try unplugging and reconnecting

### Wrong Product Retrieved
**Issue**: Barcode returns different product

**Solutions:**
1. Verify barcode-product mapping in Grocy
2. Check for duplicate barcodes
3. Update barcode in Grocy if incorrect

### Action Fails
**Issue**: Consume/Open/Add fails with error

**Solutions:**
1. Check product has sufficient stock (for consume)
2. Verify Grocy connection is healthy
3. Review browser console for errors
4. Check Grocy logs for API errors

## Best Practices

### Barcode Management
- Use standard barcode formats (EAN-13, UPC-A, etc.)
- Keep barcodes unique per product
- Test new barcodes before going live
- Document custom barcodes for non-standard items

### Workflow Efficiency
- Keep scanner near kitchen/pantry
- Scan immediately when consuming
- Add to stock right after shopping
- Review history periodically

### Data Accuracy
- Adjust quantities before confirming
- Use "Open" for partial consumption tracking
- Clear history periodically to remove clutter
- Verify actions with success messages

## Mobile Usage

### Optimizations
- Large touch targets for action buttons
- Auto-focus on barcode input
- Vertical scrolling for history
- Swipe-friendly interface

### Mobile Scanner Apps
- Use camera-based barcode scanner apps
- Copy barcode to clipboard
- Paste into Modern Grocy scanner
- Or use Bluetooth scanner with phone/tablet

## Performance

### Speed
- Barcode lookup: < 200ms
- Action execution: < 300ms
- History update: Instant (local storage)
- Page load: < 1s

### Reliability
- Offline history storage
- Retry logic for failed requests
- Clear error messages
- Graceful degradation

## Security

### Input Validation
- Barcode format validation
- Quantity bounds checking
- SQL injection protection (Grocy API)
- XSS prevention

### API Security
- Grocy API key authentication
- HTTPS in production
- Rate limiting (Grocy-side)

## Future Enhancements

### Planned Features
- [ ] Camera-based barcode scanning
- [ ] Voice confirmation of actions
- [ ] Batch scanning mode
- [ ] Barcode generation for custom items
- [ ] Shopping list integration
- [ ] Expiry date entry on add
- [ ] Price tracking on add
- [ ] Location selection on add
- [ ] Undo last action
- [ ] Export scan history

## Related Documentation

- [PRODUCT_MANAGEMENT.md](PRODUCT_MANAGEMENT.md) - Product setup guide
- [QUICKSTART.md](QUICKSTART.md) - Getting started
- [API.md](API.md) - Complete API reference
- [README.md](README.md) - Project overview

## Support

### Quick Help
1. Check barcode is in Grocy database
2. Verify scanner is working (test in notepad)
3. Ensure Modern Grocy is healthy: http://localhost:1050/health
4. Check browser console for errors

### Advanced Support
- Review logs: `docker-compose logs modern-grocy`
- Check Grocy logs: `docker-compose logs grocy`
- Test Grocy API directly
- Open GitHub issue with details

## License

This feature is part of Modern Grocy and follows the same license as the main project.

---

**Quick Start**: Navigate to http://localhost:1050/barcode and scan a barcode!
