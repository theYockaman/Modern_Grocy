# Modern Grocy

A responsive, minimalist UI for Grocy built with Python, designed to simplify grocery management across all devices - from smartphones to smart fridges.

## Overview

Modern Grocy is a streamlined interface for the Grocy API that prioritizes simplicity and ease of use. Instead of overwhelming users with complex menus and options, this project focuses on creating an intuitive control board that makes adding items quick and effortless, regardless of the device you're using.

## Key Features

- **Responsive Design**: Automatically adapts to phone, tablet, desktop, and smart fridge displays
- **Barcode Scanner**: Quick consume/open/add products by scanning barcodes
  - **Multi-API Lookup**: Automatically looks up products from multiple sources:
    - **Open Library** for books (ISBN)
    - **Open Food Facts** for food products
    - **Barcode Lookup** for comprehensive product data with pricing (optional, requires API key)
    - **UPCitemdb** for general household items
  - **Auto-Create Products**: Unknown barcodes automatically create products with full metadata and images
  - **Manual Entry Fallback**: When no API has data, prompts for product name, best before days, and price
  - **Intelligent Defaults**: Automatically calculates best before days and price estimates based on product type
  - **Rapid Scan Modes**: Auto-consume, auto-open, or auto-add for scanning 70+ items/minute
  - **Manual Mode**: Review before action for careful inventory management
  - **Persistent Settings**: Mode selection saved between sessions
- **Product Management**: Full CRUD interface for managing products with search and filtering
  - **Drag-and-Drop Image Upload**: Easy product image management
  - **Auto-populated Metadata**: Product info from external APIs
- **Simplified Control Board**: Clean, button-focused interface for quick item entry
- **Grocy API Integration**: Full integration with Grocy's powerful inventory management system
- **Device-Optimized Layouts**:
  - **Phone**: Vertical, thumb-friendly layout with large touch targets
  - **Tablet**: Grid-based layout balancing information and controls
  - **Computer**: Efficient desktop layout with keyboard shortcuts
  - **Fridge/Appliance**: Ultra-simple interface with minimal buttons and clear actions

## Enhanced Management Features

Modern Grocy improves upon the standard Grocy interface with features designed to streamline inventory management and reduce friction:

### Simplified Workflows
- **One-Touch Actions**: Add frequently used items with a single tap
- **Smart Defaults**: Automatically suggests quantities based on usage patterns
- **Batch Operations**: Add multiple items of the same type quickly
- **Undo/Redo**: Easily correct mistakes without navigating through menus

### Intelligent Automation
- **Auto-Categorization**: Automatically categorize items based on barcode data
- **Expiry Reminders**: Visual alerts for items approaching expiration
- **Smart Shopping Lists**: Auto-generate lists based on consumption patterns
- **Low Stock Alerts**: Customizable notifications when items run low

### Enhanced Visibility
- **Dashboard Overview**: At-a-glance view of inventory status
- **Visual Inventory**: Image-based item recognition for faster identification
- **Color-Coded Status**: Quick visual indicators for item freshness and stock levels
- **Usage Analytics**: Simple charts showing consumption trends

### Family-Friendly Features
- **Multi-User Support**: Different permission levels for family members
- **Kid-Friendly Mode**: Simplified interface for children to add items
- **Voice Commands**: Hands-free item entry while cooking or unloading groceries
- **Photo Recognition**: Take a picture of an item to add it

### Time-Saving Improvements
- **Recent Items**: Quick access to recently added products
- **Favorites Bar**: Pin most-used items for instant access
- **Quick Quantity Adjust**: +1, +5, -1 buttons instead of typing numbers
- **Barcode History**: Remember scanned items for faster repeat entries
- **Offline Mode**: Add items without internet, sync when connected

### Simplified Data Entry
- **Minimal Required Fields**: Only essential information needed
- **Smart Auto-Complete**: Learns from your inventory over time
- **Template Items**: Save common items with pre-filled details
- **Duplicate & Modify**: Create similar items from existing entries

### Better Mobile Experience
- **Progressive Web App**: Install on home screen, works like native app
- **Touch Optimized**: All controls designed for finger-friendly interaction
- **Gesture Support**: Swipe to delete, long-press for options
- **Camera Integration**: Quick access to barcode scanner from any screen

### Appliance Integration
- **API Webhooks**: Connect to smart home systems
- **Weight Sensors**: Auto-update quantities from smart scales
- **Receipt Scanning**: Bulk import from grocery receipts
- **Calendar Integration**: Meal planning linked to inventory

## Technology Stack

- **Backend**: Python
- **API**: Grocy REST API
- **UI Framework**: (TBD - React/Vue for web, or Python-based framework like Flask/Django with responsive templates)
- **Responsive Design**: CSS Grid/Flexbox with breakpoints for different screen sizes

## Design Philosophy

### Minimalist Interface
- Focus on essential actions: Add, Remove, View
- Large, clear buttons optimized for touch and quick interaction
- Minimal text entry - prefer barcode scanning, voice input, or quick-select options
- Visual feedback for all actions

### Smart Fridge Mode
For appliance displays (like smart fridges), the interface becomes even more streamlined:
- Large, high-contrast buttons
- Maximum 4-6 primary actions visible at once
- Quick-add common items
- Simple quantity adjustments (+/-)
- No complex navigation menus

### Responsive Breakpoints
- **Mobile**: < 768px - Single column, stacked layout
- **Tablet**: 768px - 1024px - Two-column grid layout
- **Desktop**: 1024px - 1920px - Multi-column dashboard
- **Appliance**: Custom dimensions - Ultra-simplified single-purpose screens

## Core Functionality

### Item Management
- **Quick Add**: Fast item entry with autocomplete
- **Barcode Scanning**: Add items by scanning product barcodes
- **Favorites**: Quick access to frequently added items
- **Quantity Controls**: Simple +/- buttons for adjustments

### Grocy API Integration
- Product management (add, edit, view)
- Inventory tracking
- Shopping list synchronization
- Barcode lookup
- Location management

## Getting Started

### Prerequisites
- Docker and Docker Compose installed on your system
- Git (to clone the repository)
- At least 2GB of free disk space

### Quick Start with Docker (Recommended)

The easiest way to get Modern Grocy running is with Docker, which includes both Grocy and Modern Grocy in one setup:

```bash
# Clone the repository
git clone https://github.com/yourusername/Modern_Grocy.git
cd Modern_Grocy

# Run the setup script
chmod +x setup.sh
./setup.sh

# Edit .env file with your configuration
nano .env  # or use your preferred editor

# Start everything with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f
```

**Access the Applications:**
- Modern Grocy UI: http://localhost:1050
- Grocy (for admin/setup): http://localhost:9283
- Product Management: http://localhost:1050/products
- Barcode Scanner: http://localhost:1050/barcode

**Get your Grocy API Key:**
1. Open Grocy at http://localhost:9283
2. Default credentials: admin / admin (change on first login)
3. Navigate to Settings → API Keys
4. Generate a new API key
5. Copy the API key and update it in `.env` file:
   ```bash
   GROCY_API_KEY=your-generated-api-key-here
   ```
6. Restart Modern Grocy: `docker-compose restart modern-grocy`

### Barcode Scanner

Modern Grocy includes a fast barcode scanning interface with **rapid scan modes** and **automatic product creation**:

**Features:**
- ✅ Scan barcodes to instantly lookup products
- ✅ **Multi-API Product Lookup**: Automatically queries multiple sources for product data:
  - 📚 **Open Library** for books (ISBN)
  - 🍎 **Open Food Facts** for food products
  - 📦 **UPCitemdb** for general household items
- ✅ **Auto-Create Products**: Unknown barcodes automatically create products with full metadata and images
- ✅ **Four Scan Modes**:
  - 🟦 **Manual Mode**: Review product before choosing action
  - 🔴 **Auto-Consume**: Automatically consume products as you scan (70+ items/min)
  - 🟠 **Auto-Open**: Automatically mark products as opened (70+ items/min)
  - 🟢 **Auto-Add**: Automatically add products to stock (70+ items/min)
- ✅ Adjustable quantities with +/- buttons
- ✅ Scan history with timestamps (last 20 scans)
- ✅ Works with USB/Bluetooth barcode scanners
- ✅ Mode selection persists between sessions
- ✅ Visual indicators for newly created products (🆕 badge)

**Access:** http://localhost:1050/barcode

**Documentation:** 
- [BARCODE_SCANNER.md](BARCODE_SCANNER.md) - Detailed barcode scanner usage guide
- [BARCODE_APIS.md](BARCODE_APIS.md) - Complete documentation of all barcode lookup APIs

**Test Barcodes:**
- `9780141439518` → Pride and Prejudice (Book via Open Library)
- `0018894001016` → Coca-Cola (Food via Open Food Facts)
- `1234567890` → Updated Product
- `8901234567890` → Organic Apples
- `5901234567890` → Whole Milk
- `3017620422003` → Auto-creates Nutella from Open Food Facts
- `737628064502` → Auto-creates from Open Food Facts database

### Product Management

Modern Grocy includes a comprehensive product management interface:

**Features:**
- ✅ Create new products with all Grocy fields
- ✅ Edit existing products
- ✅ Delete products with confirmation
- ✅ Real-time search filtering
- ✅ Responsive design for all devices
- ✅ Full integration with Grocy API

**Access:** http://localhost:1050/products

**Documentation:** See [PRODUCT_MANAGEMENT.md](PRODUCT_MANAGEMENT.md) for detailed usage guide.

### Manual Installation (Without Docker)

If you prefer to run without Docker:

```bash
# Clone the repository
git clone https://github.com/yourusername/Modern_Grocy.git
cd Modern_Grocy

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure application
cp .env.example .env
cp config.example.py config.py
# Edit .env and config.py with your Grocy URL and API key

# Run the application
python main.py
```

**Note:** For manual installation, you'll need a separate Grocy instance running. Point `GROCY_URL` to your existing Grocy installation.

### Running Tests

```bash
# Install test dependencies (already in requirements.txt)
pip install pytest pytest-flask pytest-cov

# Run all tests
pytest

# Run with coverage report
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_grocy_api.py
```

### Configuration Options

Edit `.env` file for Docker deployment or `config.py` for manual deployment:

| Variable | Description | Default |
|----------|-------------|---------|
| `GROCY_URL` | URL of your Grocy instance | http://grocy:80 |
| `GROCY_API_KEY` | Your Grocy API key | (required) |
| `SECRET_KEY` | Flask secret key for sessions | (generate random) |
| `DEBUG` | Enable debug mode | False |
| `FLASK_ENV` | Flask environment | production |
| `BARCODE_LOOKUP_API_KEY` | API key for Barcode Lookup service (optional) | (none) |
| `KROGER_API_KEY` | Kroger API key for pricing data (optional) | (none) |
| `KROGER_ACCESS_TOKEN` | Kroger OAuth access token (optional) | (none) |
| `KROGER_LOCATION_ID` | Kroger store location ID (optional) | 01400943 |
| `WALMART_API_KEY` | Walmart API key for pricing data (optional) | (none) |

#### Barcode Lookup API Configuration

The Barcode Lookup API provides comprehensive product data including store prices. To enable:

1. Sign up at https://www.barcodelookup.com/api
2. Get your API key (free tier: 100 requests/day)
3. Add to your `.env` file:
   ```
   BARCODE_LOOKUP_API_KEY=your-api-key-here
   ```
4. Restart the application

If not configured, the system will skip this API and use other sources (Open Food Facts, UPCitemdb).

#### Kroger API Configuration (Real-time Pricing)

The Kroger API provides real-time pricing for grocery items. To enable:

1. Sign up at https://developer.kroger.com/
2. Create an application and get your API key
3. Obtain an OAuth access token (see Kroger API documentation)
4. (Optional) Find your local store's location ID from the Kroger API
5. Add to your `.env` file:
   ```
   KROGER_API_KEY=your-api-key-here
   KROGER_ACCESS_TOKEN=your-oauth-token-here
   KROGER_LOCATION_ID=01400943
   ```
6. Restart the application

#### Walmart API Configuration (Real-time Pricing)

The Walmart API provides real-time pricing for products. To enable:

1. Sign up at https://developer.walmart.com/
2. Create an application and get your API key
3. Add to your `.env` file:
   ```
   WALMART_API_KEY=your-api-key-here
   ```
4. Restart the application

**Note:** Pricing APIs are optional. If not configured, the system will use other data sources (Open Food Facts, UPCitemdb) or estimate pricing based on similar products.

### Docker Commands

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f modern-grocy

# Rebuild after code changes
docker-compose up -d --build

# Remove all data (WARNING: Deletes Grocy data!)
docker-compose down -v
```

## MCP tools

AI clients such as Winston or Claude Desktop can check and update the household's food through
[MCP](https://modelcontextprotocol.io). It is off until you switch it on, and every client signs in with its own token.

| Tool | What it does | Asks first |
| --- | --- | --- |
| `find_product` | Find a product's id by name | no |
| `find_stock` | What's in stock, how much is opened, and what expires soon | no |
| `list_shopping_list` | What's on the shopping list | no |
| `add_to_shopping_list` | Put a product on the shopping list | yes |
| `add_stock`, `use_stock`, `mark_opened` | Record that something was bought, used up (or spoiled), or opened | yes |

No tool deletes a product, empties the shopping list or looks a barcode up online.

1. Switch it on: put `MCP_ENABLED=true` in `.env`, then `docker compose --profile mcp up -d --build`. That starts a
   small `modern-grocy-mcp` service beside the app, which reaches Grocy the same way.
2. Make a token for one client, as one Grocy user:
   `docker compose exec modern-grocy-mcp python mcp_server.py create Winston --user <grocy username>`. It is shown
   once and only reads. Add `--write` for a client that asks you before it changes anything.
3. Give the client the address `http://127.0.0.1:1051/mcp` and the header `Authorization: Bearer <token>`.

It answers only on this computer, and web pages from other sites are refused (`MCP_ALLOWED_ORIGINS` lists any you
trust). `python mcp_server.py list` shows the tokens and `revoke <id>` stops one at once; removing the Grocy user stops
theirs too. Only their hashes are stored, in `var/mcp-tokens.json`. Calls are logged without their contents. Without
Docker, run `pip install -r requirements-mcp.txt` and then `python mcp_server.py serve`. A client that starts programs
itself can run `python mcp_server.py stdio` with the token in `MODERN_GROCY_MCP_TOKEN`.

## Project Structure
```
Modern_Grocy/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── grocy_api.py          # Grocy API wrapper
│   └── routes.py             # Application routes
├── static/
│   ├── css/
│   │   └── responsive.css    # Responsive styles
│   └── js/
│       ├── app.js            # Core JavaScript
│       ├── mobile.js         # Mobile view logic
│       ├── tablet.js         # Tablet view logic
│       ├── desktop.js        # Desktop view logic
│       └── appliance.js      # Appliance/fridge view logic
├── templates/
│   ├── base.html             # Base template
│   ├── mobile.html           # Mobile view
│   ├── tablet.html           # Tablet view
│   ├── desktop.html          # Desktop view
│   └── appliance.html        # Appliance/fridge view
├── tests/
│   ├── __init__.py
│   ├── conftest.py           # Pytest configuration
│   ├── test_grocy_api.py     # API wrapper tests
│   └── test_routes.py        # Route tests
├── .env.example              # Environment variables template
├── .gitignore                # Git ignore file
├── config.example.py         # Configuration template
├── docker-compose.yml        # Docker Compose configuration
├── Dockerfile                # Docker image definition
├── main.py                   # Application entry point
├── requirements.txt          # Python dependencies
├── setup.sh                  # Setup script
└── README.md                 # This file
```

## UI Mockup Concepts

### Mobile View (Phone)
- Full-screen single item focus
- Bottom navigation bar
- Large thumb-friendly buttons
- Swipe gestures for quick actions

### Tablet View
- Split-screen: item list + details
- Grid of quick-add buttons
- Side panel for shopping list

### Desktop View
- Dashboard layout with multiple widgets
- Keyboard shortcuts enabled
- Bulk operations available
- Advanced filtering options

### Appliance/Fridge View
- 4 large buttons maximum on screen
- "Add Item" - "Remove Item" - "View List" - "Done"
- Auto-timeout to home screen
- High contrast, readable from distance

## Development Roadmap

- [x] Set up Python Flask/Django backend
- [x] Implement Grocy API wrapper
- [x] Create responsive base templates
- [x] Design mobile-first interface
- [x] Create appliance-optimized view
- [x] Add comprehensive test suite
- [x] Docker containerization with Grocy
- [ ] Add barcode scanning support (hardware dependent)
- [ ] Implement voice input (optional)
- [ ] Add offline mode with sync
- [ ] Implement user preferences and favorites
- [ ] Add dark mode support
- [ ] Progressive Web App (PWA) support
- [ ] Multi-language support
- [ ] Advanced analytics dashboard
- [ ] Recipe integration
- [ ] Meal planning features

## Troubleshooting

### Grocy Connection Issues
```bash
# Check if Grocy is running
docker-compose ps

# Check Grocy logs
docker-compose logs grocy

# Restart Grocy
docker-compose restart grocy
```

### API Key Issues
1. Ensure you've generated an API key in Grocy
2. Check that the API key is correctly set in `.env`
3. Restart Modern Grocy after updating the API key

### Port Conflicts
If ports 1050 or 9283 are already in use:
```yaml
# Edit docker-compose.yml and change the ports:
services:
  modern-grocy:
    ports:
      - "1051:5000"  # Change 1051 to your preferred port
  grocy:
    ports:
      - "9284:80"     # Change 9284 to your preferred port
```

### 401 Unauthorized Error
If you see "401 Client Error: Unauthorized" in the logs:

1. **Make sure you've generated an API key in Grocy:**
   - Visit http://localhost:9283
   - Login with admin/admin
   - Go to Settings → API Keys
   - Create a new API key

2. **Update your .env file:**
   ```bash
   GROCY_API_KEY=your-actual-api-key-here
   ```

3. **Restart Modern Grocy:**
   ```bash
   docker-compose restart modern-grocy
   ```

4. **Check the logs:**
   ```bash
   docker-compose logs modern-grocy
   ```

### Database Reset
To start fresh with Grocy:
```bash
# Stop containers and remove volumes
docker-compose down -v

# Start again
docker-compose up -d
```

## Performance Considerations

- **Caching**: Consider implementing Redis for caching API responses
- **Database**: Grocy uses SQLite by default, which is suitable for home use
- **Scaling**: For high-traffic deployments, use multiple worker processes
- **CDN**: Consider serving static assets via CDN for production

## Security Best Practices

1. **Change Default Passwords**: Always change Grocy's default admin password
2. **Use Strong API Keys**: Generate secure API keys in Grocy
3. **HTTPS**: Use a reverse proxy (nginx/Traefik) with SSL certificates
4. **Network Isolation**: Use Docker networks to isolate services
5. **Regular Updates**: Keep Docker images and dependencies updated

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### Development Setup
```bash
# Fork and clone the repository
git clone https://github.com/yourusername/Modern_Grocy.git
cd Modern_Grocy

# Create a feature branch
git checkout -b feature/your-feature-name

# Make your changes and test
pytest

# Format code
black app/ tests/
flake8 app/ tests/

# Commit and push
git add .
git commit -m "Add your feature"
git push origin feature/your-feature-name
```

### Code Style
- Follow PEP 8 for Python code
- Use Black for code formatting
- Write tests for new features
- Update documentation as needed

## License

MIT License - See LICENSE file for details

## Documentation

- [README.md](README.md) - This file (overview)
- [QUICKSTART.md](QUICKSTART.md) - Quick start guide
- [API.md](API.md) - API documentation
- [DEPLOYMENT.md](DEPLOYMENT.md) - Deployment guide
- [BARCODE_SCANNER.md](BARCODE_SCANNER.md) - Barcode scanner guide
- [PRODUCT_MANAGEMENT.md](PRODUCT_MANAGEMENT.md) - Product management guide
- [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Technical summary
- [VERIFICATION.md](VERIFICATION.md) - Testing and verification

## Acknowledgments

- [Grocy](https://grocy.info/) - The excellent grocery management solution
- [Flask](https://flask.palletsprojects.com/) - Web framework
- [Docker](https://www.docker.com/) - Containerization platform
- All contributors and testers

## Support

- **Issues**: Report bugs on [GitHub Issues](https://github.com/yourusername/Modern_Grocy/issues)
- **Discussions**: Ask questions in [GitHub Discussions](https://github.com/yourusername/Modern_Grocy/discussions)
- **Documentation**: Check the [Wiki](https://github.com/yourusername/Modern_Grocy/wiki)

## Screenshots

### Mobile View
(Add screenshot showing mobile interface with large buttons)

### Tablet View  
(Add screenshot showing split-screen tablet layout)

### Desktop View
(Add screenshot showing full dashboard)

### Appliance/Fridge View
(Add screenshot showing simplified large-button interface)

---

**Note**: This project is not affiliated with Grocy. It's an independent UI wrapper that uses the Grocy API.