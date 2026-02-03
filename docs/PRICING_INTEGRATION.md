# Pricing Integration

Modern Grocy integrates with multiple pricing APIs to provide real-time price data when adding products from external sources.

## Overview

When scanning a barcode or adding a product, Modern Grocy automatically queries pricing APIs to retrieve current market prices. This ensures accurate inventory valuation and helps with budget tracking.

## Supported Pricing APIs

### 1. Kroger API (Priority 1 - Grocery Items)

**Best for:** Grocery products, food items, beverages

**Data Provided:**
- Regular retail price
- Promotional/sale price
- Location-specific pricing
- Price per unit

**Setup:**

1. Create a Kroger Developer account at https://developer.kroger.com/
2. Create a new application to get your API credentials
3. Generate an OAuth access token (see Kroger API documentation)
4. Add to your `.env` file:
   ```bash
   KROGER_API_KEY=your-api-key-here
   KROGER_ACCESS_TOKEN=your-oauth-access-token
   KROGER_LOCATION_ID=01400943  # Optional - defaults to sample store
   ```
5. Restart the application

**Finding Your Store Location ID:**
- Use the Kroger Location API to find stores near you
- Location IDs are 8-digit numbers
- Default location ID (01400943) is used if not specified

**OAuth Token Management:**
- Kroger tokens expire after a set period
- You'll need to refresh tokens periodically
- See Kroger's OAuth documentation for token refresh flows

### 2. Walmart API (Priority 2 - General Products)

**Best for:** General household products, electronics, toys, etc.

**Data Provided:**
- Sale price
- Regular price (when available)
- Current pricing from Walmart stores

**Setup:**

1. Create a Walmart Developer account at https://developer.walmart.com/
2. Create a new application to get your API key
3. Add to your `.env` file:
   ```bash
   WALMART_API_KEY=your-api-key-here
   ```
4. Restart the application

**Coverage:**
- Wide product selection beyond groceries
- Competitive pricing data
- No OAuth required (simpler setup than Kroger)

### 3. Barcode Lookup API (Priority 3 - Fallback)

**Best for:** General products when specialized APIs don't return data

**Data Provided:**
- Store pricing from multiple retailers
- Average market price
- Currency conversion support

**Setup:**

1. Sign up at https://www.barcodelookup.com/api
2. Get your API key (free tier: 100 requests/day)
3. Add to your `.env` file:
   ```bash
   BARCODE_LOOKUP_API_KEY=your-api-key-here
   ```
4. Restart the application

## Pricing Lookup Flow

When a product is scanned or added:

```
1. Scan Barcode
   ↓
2. Lookup Product Info (Open Food Facts, Open Library, etc.)
   ↓
3. PARALLEL: Lookup Pricing
   ├─→ Try Kroger API (if food product)
   ├─→ Try Walmart API (if Kroger failed)
   └─→ Try Barcode Lookup API (if both failed)
   ↓
4. Use Best Available Price
   ├─→ Real-time API price (preferred)
   └─→ Estimated price from similar products (fallback)
   ↓
5. Create/Update Product with Price
```

## Price Data in Grocy

Prices are stored in Grocy's product database:

- **Field:** `price` in product object
- **Format:** Decimal number (e.g., 3.99)
- **Currency:** Defaults to USD, configurable per Grocy instance
- **Usage:** Used for inventory valuation, budget tracking, shopping lists

## Testing Your Integration

Run the pricing test script to verify your API setup:

```bash
python test_pricing.py
```

This will:
- Check which API keys are configured
- Test pricing lookups for sample products
- Display results and any errors
- Provide setup instructions for missing APIs

## API Rate Limits and Costs

### Kroger API
- **Free Tier:** Yes (with approved application)
- **Rate Limits:** Varies by application
- **Requires OAuth:** Yes
- **Best for:** High-volume grocery applications

### Walmart API
- **Free Tier:** Yes
- **Rate Limits:** Varies by application
- **Requires OAuth:** No
- **Best for:** General product lookups

### Barcode Lookup API
- **Free Tier:** 100 requests/day
- **Paid Tiers:** Starting at $9.99/month for 1,000 requests/day
- **Rate Limits:** Based on tier
- **Best for:** Light usage or fallback

## Fallback Behavior

If no pricing APIs are configured or all fail to return data:

1. **Price Estimation:** System estimates price based on similar products already in your Grocy inventory
2. **Manual Entry:** User can manually enter a price when adding the product
3. **Zero Price:** Product is created with no price (can be updated later)

The system continues to function normally even without pricing APIs configured.

## Privacy and Security

- API keys should never be committed to version control
- Store all API keys in `.env` file (not tracked by git)
- Kroger OAuth tokens should be refreshed regularly
- API requests include no personal information (only UPC/barcode)

## Troubleshooting

### "No price data found" messages

**Possible causes:**
- Product not available in queried APIs
- API keys not configured
- Rate limits exceeded
- OAuth token expired (Kroger)

**Solutions:**
- Verify API keys in `.env` file
- Check API key validity in respective developer portals
- Run `test_pricing.py` to diagnose configuration issues
- Refresh OAuth token for Kroger

### Incorrect prices

**Possible causes:**
- Location-specific pricing differences
- Promotional pricing vs regular pricing
- Currency conversion issues

**Solutions:**
- Verify `KROGER_LOCATION_ID` matches your area
- Check if promotional pricing is active
- Manually update prices after product creation

### API Timeouts

**Possible causes:**
- Slow network connection
- API service issues
- Rate limiting

**Solutions:**
- System automatically falls back to next API
- Price estimation kicks in as final fallback
- Try again later or check API status pages

## Best Practices

1. **Configure Multiple APIs:** Set up both Kroger and Walmart for best coverage
2. **Monitor Rate Limits:** Track your API usage to avoid exceeding limits
3. **Regular Token Refresh:** Set up automated Kroger token refresh if using heavily
4. **Verify Prices:** Occasionally spot-check prices for accuracy
5. **Update Prices:** Use Grocy's price update features to keep prices current

## Future Enhancements

Potential additions for pricing:

- [ ] Amazon API integration
- [ ] Target API integration
- [ ] Historical price tracking
- [ ] Price comparison across stores
- [ ] Automatic price updates for existing products
- [ ] Price alerts for deals/sales
- [ ] Currency conversion support
- [ ] Regional pricing support

## Related Documentation

- [BARCODE_APIS.md](BARCODE_APIS.md) - Complete barcode lookup API documentation
- [BARCODE_AUTO_CREATE.md](BARCODE_AUTO_CREATE.md) - Automatic product creation
- [README.md](../README.md) - Main project documentation
