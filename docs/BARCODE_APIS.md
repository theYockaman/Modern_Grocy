# Barcode Lookup APIs

Modern Grocy supports multiple barcode lookup APIs to automatically populate product information when scanning barcodes.

## Supported APIs

### 1. Open Library (Books - ISBN)
**Used for:** Books identified by ISBN-10 or ISBN-13 barcodes

**Detection:** Barcodes starting with 978 or 979 (standard ISBN prefixes)

**Data Retrieved:**
- Book title
- Authors (stored as "brand")
- Publisher
- Publication date
- Number of pages
- Cover images
- Subtitle/description

**API Endpoint:** `https://openlibrary.org/api/books`

**Example Barcodes:**
- `9780141439518` - Pride and Prejudice by Jane Austen
- `9780547928227` - The Hobbit by J.R.R. Tolkien
- `9780316769174` - The Catcher in the Rye by J.D. Salinger

### 2. Open Food Facts (Food Products)
**Used for:** Food and beverage products with UPC/EAN barcodes

**Detection:** Primary fallback after book detection

**Data Retrieved:**
- Product name
- Brand
- Description
- Quantity/serving size
- Categories
- Product images
- Ingredients list
- Nutritional information (calories, fat, carbs, protein, salt)

**API Endpoint:** `https://world.openfoodfacts.org/api/v2/product`

**Example Barcodes:**
- `0018894001016` - Coca-Cola
- `0012000171291` - Pepsi
- `0041520893416` - Nutella

### 3. Barcode Lookup (Comprehensive Product Database)
**Used for:** General products, includes **REAL pricing information from stores**

**Detection:** Third fallback after Open Food Facts

**Data Retrieved:**
- Product title/name
- Brand/manufacturer
- Description
- Category
- Product images
- Model number
- **🏷️ Actual store prices** (extracted from multiple retailers when available)

**API Endpoint:** `https://api.barcodelookup.com/v3/products`

**Configuration:** Requires API key set in `BARCODE_LOOKUP_API_KEY` environment variable
- Sign up at: https://www.barcodelookup.com/api
- Free tier: 100 requests/day
- Paid tiers available for higher volumes

**Price Extraction:** System automatically extracts the first available price from store listings. Supports USD, GBP, EUR and other currencies (converted to numeric values).

**Example Barcodes:**
- `012000073205` - Pepsi Cola 12oz Can (with real pricing)
- `074175010508` - Paper Mate Pens (with real pricing)
- `885909950805` - Apple AirPods (with real pricing)

### 4. UPCitemdb (General Products)
**Used for:** General household items, electronics, toys, and other products

**Detection:** Final fallback if Open Library and Open Food Facts return no data

**Data Retrieved:**
- Product title
- Brand
- Description
- Category
- Model number
- Product images
- UPC code

**API Endpoint:** `https://api.upcitemdb.com/prod/trial/lookup`

**Note:** Uses free trial tier with rate limits

**Example Barcodes:**
- General household goods
- Electronics
- Toys and games
- Office supplies

## Pricing APIs

Modern Grocy integrates with specialized pricing APIs to provide **real-time pricing information** when adding products:

### 5. Kroger API (Grocery Pricing)
**Used for:** Real-time pricing for grocery products from Kroger stores

**Data Retrieved:**
- Regular price
- Promotional/sale price
- Store location pricing
- Price per unit
- Currency (USD)

**API Endpoint:** `https://api.kroger.com/v1/products`

**Configuration:** Requires API credentials
1. Sign up at: https://developer.kroger.com/
2. Create an application to get API key
3. Obtain OAuth access token (see Kroger API docs)
4. Set environment variables:
   ```
   KROGER_API_KEY=your-api-key
   KROGER_ACCESS_TOKEN=your-oauth-token
   KROGER_LOCATION_ID=01400943  # Optional - defaults to sample location
   ```

**Priority:** Called FIRST for pricing lookups on food items

**Benefits:**
- Most accurate grocery pricing
- Includes promotional pricing
- Location-specific prices

### 6. Walmart API (General Product Pricing)
**Used for:** Real-time pricing for products from Walmart

**Data Retrieved:**
- Sale price
- Regular price (when available)
- Currency (USD)

**API Endpoint:** `https://api.walmartlabs.com/v1/items`

**Configuration:** Requires API key
1. Sign up at: https://developer.walmart.com/
2. Create an application to get API key
3. Set environment variable:
   ```
   WALMART_API_KEY=your-api-key
   ```

**Priority:** Called SECOND for pricing lookups (after Kroger)

**Benefits:**
- Wide product coverage
- Competitive pricing data
- Simple integration

## API Lookup Flow

When you scan a barcode, Modern Grocy follows this priority order:

1. **ISBN Detection** (Books)
   - Checks if barcode starts with 978/979 and length is 10 or 13
   - Queries Open Library API
   - If found → Creates product with book metadata

2. **Food Product Lookup**
   - Queries Open Food Facts API
   - **Pricing Integration:** Calls pricing APIs (Kroger → Walmart) for real-time prices
   - If found → Creates product with food metadata and pricing

3. **Barcode Lookup API** (if configured)
   - Queries Barcode Lookup API
   - If found → Creates product with comprehensive metadata (including prices)
   - Requires API key in environment variable

4. **General Product Lookup**
   - Queries UPCitemdb API
   - If found → Creates product with general metadata

5. **Manual Entry Fallback**
   - If no API returns data → Prompts user for manual entry
   - User must provide: Product name (required)
   - Optional: Best before days, estimated price

## Pricing Lookup Flow

Modern Grocy uses a dedicated pricing lookup system that runs alongside product data APIs:

1. **Kroger API** (Priority 1 - Grocery Items)
   - Queries Kroger's product API with barcode
   - Returns regular price and promotional pricing
   - Location-specific pricing based on `KROGER_LOCATION_ID`
   - Requires API key + OAuth token

2. **Walmart API** (Priority 2 - General Products)
   - Queries Walmart's item API with UPC
   - Returns sale price data
   - Wide product coverage beyond groceries
   - Requires API key

3. **Barcode Lookup API** (Priority 3 - Fallback)
   - Extracts pricing from store listings
   - Returns first available price from retailers
   - Supports multiple currencies

4. **Price Estimation** (Final Fallback)
   - Uses similar product prices from Grocy database
   - Provides reasonable estimate when no API data available

**Note:** Pricing APIs are called independently and do not block product lookup if they fail or return no data.

## Product Creation

Products are created with all available metadata, including images, best before days, and price (actual or estimated). Manual entry is required only when no API returns data.

## Price Handling

Modern Grocy intelligently handles product pricing in the following priority:

1. **🏷️ Real-Time API Price** (highest priority)
   - Kroger API pricing (groceries)
   - Walmart API pricing (general products)
   - Barcode Lookup API pricing (fallback)
   - Real market prices from retailers
   - Automatically parsed, supporting USD, GBP, EUR, etc.

2. **💰 Estimated Price** (fallback)2. **📊 Estimated Price** (fallback)
   - Category-based estimation when no API price available
   - Books: $9.99 - $15.99 (based on page count)
   - Food: $2.49 - $8.99 (based on category)
   - General products: $0 (unable to estimate)

3. **👤 Manual Entry** (last resort)
   - User can override any price during manual product creation
   - Defaults to $0 if left empty

**Logging:** Check application logs to see whether actual API prices or estimates are being used for each product.

## Rate Limits & Costs

### Open Library
- ✅ Free and unlimited
- No API key required
- Community-driven database

### Open Food Facts
- ✅ Free and unlimited
- No API key required
- Community-driven database
- Encourages contributions

### Barcode Lookup
- 🔑 Requires API key
- Free tier: 100 requests/day
- **Provides actual store prices** 🏷️
- Paid tiers available for higher volumes
- Best source for pricing data

### UPCitemdb
- ⚠️ Free trial tier (100 requests/day)
- Rate limited
- Paid tiers available for higher volumes
- Consider API key for production use

## Manual Product Entry

When no API returns product data, Modern Grocy now prompts for manual entry instead of creating a generic product.

### Manual Entry Modal

**Triggered when:**
- All APIs return no data for the scanned barcode
- Product doesn't exist in any external database

**Required Information:**
- **Product Name**: Must be provided by user

**Optional Information:**
- **Best Before Days**: Defaults to -1 (no expiration)
  - Set to -1 for non-perishable items
  - Enter number of days for perishable items
- **Estimated Price**: Defaults to $0.00
  - For reference only
  - Does not set actual purchase price in Grocy

**Benefits:**
- Ensures all products have meaningful names
- Reduces need for post-creation editing
- Captures expiration and pricing data upfront
- Better product catalog quality

### Workflow
1. Scan unknown barcode
2. System checks all APIs (Open Library → Open Food Facts → Barcode Lookup → UPCitemdb)
3. If not found, modal appears automatically
4. User enters product details
5. Product created immediately with provided data
6. User can proceed with stock operations (add, consume, open)

## Troubleshooting

### Product Not Found
- Try alternative barcode formats (with/without check digit)
- Some regional products may not be in databases
- Manual entry modal will appear for you to add details

### API Timeout
- Default timeout is 5 seconds per API
- Check internet connectivity
- APIs may be temporarily unavailable
- Will fall back to manual entry

### Image Download Failures
- Images are optional
- Product still created without image
- Can manually upload image later

### Rate Limiting
- UPCitemdb and Barcode Lookup free tiers have daily limits
- Consider caching results
- Upgrade to paid tier for high volume

## Future Enhancements

Potential additional APIs to integrate:

- **Amazon Product API** - Comprehensive product data
- **Google Books API** - Alternative book source
- **Walmart API** - Product information with pricing
- **Target API** - Product and availability data
- **USDA FoodData Central** - Detailed nutritional data
- **Kroger API** - Grocery product data with pricing

## Contributing

Found a useful barcode API? Open a PR or issue on GitHub!
