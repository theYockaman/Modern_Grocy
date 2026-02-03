#!/usr/bin/env python3
"""
Test script for pricing API integration
Tests Kroger and Walmart API pricing lookups
"""

import os
import sys
from app.barcode_service import BarcodeService

def test_pricing_apis():
    """Test the pricing API integrations"""
    
    print("=" * 60)
    print("Modern Grocy - Pricing API Test")
    print("=" * 60)
    print()
    
    # Check for API keys
    print("Checking API Configuration:")
    print("-" * 60)
    
    kroger_key = os.environ.get('KROGER_API_KEY', '')
    kroger_token = os.environ.get('KROGER_ACCESS_TOKEN', '')
    walmart_key = os.environ.get('WALMART_API_KEY', '')
    barcode_lookup_key = os.environ.get('BARCODE_LOOKUP_API_KEY', '')
    
    print(f"Kroger API Key: {'✓ Configured' if kroger_key else '✗ Not configured'}")
    print(f"Kroger Access Token: {'✓ Configured' if kroger_token else '✗ Not configured'}")
    print(f"Walmart API Key: {'✓ Configured' if walmart_key else '✗ Not configured'}")
    print(f"Barcode Lookup Key: {'✓ Configured' if barcode_lookup_key else '✗ Not configured'}")
    print()
    
    # Test barcodes
    test_barcodes = [
        ("0018894001016", "Coca-Cola (Food product)"),
        ("0012000171291", "Pepsi (Food product)"),
        ("3017620422003", "Nutella (Food product)"),
        ("737628064502", "General food product"),
    ]
    
    print("Testing Price Lookups:")
    print("-" * 60)
    print()
    
    for barcode, description in test_barcodes:
        print(f"Testing: {barcode} - {description}")
        print(f"  Looking up pricing...")
        
        # Test the pricing lookup
        price_data = BarcodeService.lookup_price(barcode)
        
        if price_data:
            print(f"  ✓ Price found: ${price_data['price']:.2f} from {price_data['source']}")
        else:
            print(f"  ✗ No price data found")
        
        print()
    
    print("=" * 60)
    print("Test Complete")
    print("=" * 60)
    print()
    
    # Provide setup instructions if APIs not configured
    if not any([kroger_key and kroger_token, walmart_key, barcode_lookup_key]):
        print("📝 Setup Instructions:")
        print()
        print("To enable pricing APIs, add the following to your .env file:")
        print()
        
        if not (kroger_key and kroger_token):
            print("# Kroger API (for grocery pricing)")
            print("KROGER_API_KEY=your-api-key")
            print("KROGER_ACCESS_TOKEN=your-oauth-token")
            print("KROGER_LOCATION_ID=01400943")
            print("# Get keys at: https://developer.kroger.com/")
            print()
        
        if not walmart_key:
            print("# Walmart API (for general product pricing)")
            print("WALMART_API_KEY=your-api-key")
            print("# Get keys at: https://developer.walmart.com/")
            print()
        
        if not barcode_lookup_key:
            print("# Barcode Lookup API (fallback pricing)")
            print("BARCODE_LOOKUP_API_KEY=your-api-key")
            print("# Get keys at: https://www.barcodelookup.com/api")
            print()

if __name__ == '__main__':
    test_pricing_apis()
