"""
External Barcode Lookup Service
Supports multiple APIs:
- Open Food Facts (food products)
- Open Library (books via ISBN)
- UPCitemdb (general products)
- Barcode Lookup (comprehensive product database)
"""
import requests
import logging
import os
import hashlib
from typing import Dict, Optional, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)


class BarcodeService:
    """Service for looking up product information from external APIs"""
    
    # API URLs
    OPENFOODFACTS_URL = "https://world.openfoodfacts.org/api/v2/product"
    OPENLIBRARY_ISBN_URL = "https://openlibrary.org/api/books"
    UPCITEMDB_URL = "https://api.upcitemdb.com/prod/trial/lookup"
    BARCODELOOKUP_URL = "https://api.barcodelookup.com/v3/products"
    KROGER_API_URL = "https://api.kroger.com/v1/products"
    WALMART_API_URL = "https://api.walmart.com/v1/items"
    
    @staticmethod
    def lookup_barcode(barcode: str) -> Optional[Dict]:
        """
        Look up product information from multiple APIs based on barcode type
        Tries APIs in order: Open Library (books) -> Open Food Facts (food) -> Barcode Lookup -> UPCitemdb (general)
        
        Args:
            barcode: Product barcode (UPC, EAN, ISBN, etc.)
            
        Returns:
            Dictionary with product information, None if not found, or dict with 'manual_entry_required' flag
        """
        # Determine barcode type and try appropriate APIs
        
        # Check if it's an ISBN (10 or 13 digits, books)
        if len(barcode) in [10, 13] and (barcode.startswith('978') or barcode.startswith('979')):
            logger.info(f"Detected ISBN barcode: {barcode}, trying Open Library")
            book_data = BarcodeService.lookup_book(barcode)
            if book_data:
                return book_data
        
        # Try Open Food Facts for food products
        logger.info(f"Trying Open Food Facts for barcode: {barcode}")
        food_data = BarcodeService.lookup_food(barcode)
        if food_data:
            return food_data
        
        # Try Barcode Lookup API (comprehensive database)
        logger.info(f"Trying Barcode Lookup for barcode: {barcode}")
        barcode_lookup_data = BarcodeService.lookup_barcode_lookup_api(barcode)
        if barcode_lookup_data:
            return barcode_lookup_data
        
        # Try UPCitemdb for general products
        logger.info(f"Trying UPCitemdb for barcode: {barcode}")
        general_data = BarcodeService.lookup_general_product(barcode)
        if general_data:
            return general_data
        
        logger.warning(f"No product data found for barcode {barcode} from any API")
        # Return a flag indicating manual entry is needed
        return {
            'manual_entry_required': True,
            'barcode': barcode,
            'name': '',  # Empty name will trigger manual entry
            'description': '',
            'categories': '',
            'product_type': 'unknown'
        }
    
    @staticmethod
    def lookup_book(isbn: str) -> Optional[Dict]:
        """
        Look up book information from Open Library API
        
        Args:
            isbn: ISBN-10 or ISBN-13
            
        Returns:
            Dictionary with book information or None if not found
        """
        try:
            # Open Library API uses bibkeys parameter
            url = f"{BarcodeService.OPENLIBRARY_ISBN_URL}"
            params = {
                'bibkeys': f'ISBN:{isbn}',
                'format': 'json',
                'jscmd': 'data'
            }
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code != 200:
                logger.warning(f"Open Library returned status {response.status_code} for ISBN {isbn}")
                return None
            
            data = response.json()
            book_key = f'ISBN:{isbn}'
            
            if book_key not in data:
                logger.info(f"Book not found in Open Library: {isbn}")
                return None
            
            book = data[book_key]
            
            # Extract book information
            product_info = {
                'name': book.get('title', f'Book {isbn}'),
                'description': book.get('subtitle', ''),
                'barcode': isbn,
                'brand': ', '.join([author.get('name', '') for author in book.get('authors', [])[:2]]),  # Use authors as "brand"
                'quantity': f"{book.get('number_of_pages', 'Unknown')} pages",
                'categories': 'Books',
                'image_url': book.get('cover', {}).get('large', '') or book.get('cover', {}).get('medium', ''),
                'image_small_url': book.get('cover', {}).get('small', ''),
                'ingredients': '',  # Not applicable for books
                'price': None,
                'product_type': 'book',
                'publisher': ', '.join([pub.get('name', '') for pub in book.get('publishers', [])]),
                'publish_date': book.get('publish_date', ''),
            }
            
            logger.info(f"Successfully retrieved book info from Open Library: {product_info['name']}")
            return product_info
            
        except requests.exceptions.Timeout:
            logger.error(f"Timeout looking up ISBN {isbn} in Open Library")
            return None
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error looking up ISBN {isbn} in Open Library: {str(e)}")
            return None
            
        except Exception as e:
            logger.error(f"Unexpected error looking up ISBN {isbn}: {str(e)}")
            return None
    
    @staticmethod
    def lookup_general_product(barcode: str) -> Optional[Dict]:
        """
        Look up general product information from UPCitemdb API (trial/free tier)
        
        Args:
            barcode: Product barcode (UPC/EAN)
            
        Returns:
            Dictionary with product information or None if not found
        """
        try:
            url = BarcodeService.UPCITEMDB_URL
            params = {'upc': barcode}
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code != 200:
                logger.warning(f"UPCitemdb returned status {response.status_code} for barcode {barcode}")
                return None
            
            data = response.json()
            
            if data.get('code') != 'OK' or not data.get('items'):
                logger.info(f"Product not found in UPCitemdb: {barcode}")
                return None
            
            item = data['items'][0]  # Get first result
            
            # Extract product information
            product_info = {
                'name': item.get('title', f'Product {barcode}'),
                'description': item.get('description', ''),
                'barcode': barcode,
                'brand': item.get('brand', ''),
                'quantity': '',
                'categories': item.get('category', ''),
                'image_url': item.get('images', [''])[0] if item.get('images') else '',
                'image_small_url': item.get('images', [''])[0] if item.get('images') else '',
                'ingredients': '',
                'price': None,
                'product_type': 'general',
                'upc': item.get('upc', barcode),
                'model': item.get('model', ''),
            }
            
            logger.info(f"Successfully retrieved product info from UPCitemdb: {product_info['name']}")
            return product_info
            
        except requests.exceptions.Timeout:
            logger.error(f"Timeout looking up barcode {barcode} in UPCitemdb")
            return None
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error looking up barcode {barcode} in UPCitemdb: {str(e)}")
            return None
    
    @staticmethod
    def lookup_barcode_lookup_api(barcode: str) -> Optional[Dict]:
        """
        Look up product information from Barcode Lookup API
        Note: Requires API key for production use. Free tier available.
        
        Args:
            barcode: Product barcode (UPC/EAN)
            
        Returns:
            Dictionary with product information or None if not found
        """
        try:
            # Check for API key in environment
            api_key = os.environ.get('BARCODE_LOOKUP_API_KEY', '')
            
            if not api_key:
                logger.info("Barcode Lookup API key not configured, skipping")
                return None
            
            url = BarcodeService.BARCODELOOKUP_URL
            params = {'barcode': barcode, 'key': api_key, 'formatted': 'y'}
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 404:
                logger.info(f"Product not found in Barcode Lookup: {barcode}")
                return None
                
            if response.status_code != 200:
                logger.warning(f"Barcode Lookup returned status {response.status_code} for barcode {barcode}")
                return None
            
            data = response.json()
            
            if not data.get('products'):
                logger.info(f"Product not found in Barcode Lookup: {barcode}")
                return None
            
            item = data['products'][0]  # Get first result
            
            # Extract price from stores if available
            price = None
            stores = item.get('stores', [])
            if stores:
                # Try to get price from first store that has one
                for store in stores:
                    store_price = store.get('price', 0)
                    if store_price and store_price > 0:
                        try:
                            # Remove currency symbols and parse
                            price_str = str(store_price).replace('$', '').replace('£', '').replace('€', '').strip()
                            price = float(price_str)
                            logger.info(f"Found price from {store.get('store_name', 'store')}: ${price:.2f}")
                            break
                        except (ValueError, TypeError):
                            continue
            
            # Extract product information
            product_info = {
                'name': item.get('title', '') or item.get('product_name', f'Product {barcode}'),
                'description': item.get('description', ''),
                'barcode': barcode,
                'brand': item.get('brand', '') or item.get('manufacturer', ''),
                'quantity': '',
                'categories': item.get('category', ''),
                'image_url': item.get('images', [''])[0] if item.get('images') else '',
                'image_small_url': item.get('images', [''])[0] if item.get('images') else '',
                'ingredients': '',
                'price': price,
                'product_type': 'general',
                'upc': item.get('barcode_number', barcode),
                'model': item.get('model', ''),
            }
            
            price_info = f"with price ${price:.2f}" if price else "(no price available)"
            logger.info(f"Successfully retrieved product info from Barcode Lookup: {product_info['name']} {price_info}")
            return product_info
            
        except requests.exceptions.Timeout:
            logger.error(f"Timeout looking up barcode {barcode} in Barcode Lookup")
            return None
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error looking up barcode {barcode} in Barcode Lookup: {str(e)}")
            return None
            
        except Exception as e:
            logger.error(f"Unexpected error looking up barcode {barcode} in UPCitemdb: {str(e)}")
            return None
    
    @staticmethod
    def lookup_food(barcode: str) -> Optional[Dict]:
        """
        Look up food product information from Open Food Facts
        
        Args:
            barcode: Product barcode
            
        Returns:
            Dictionary with product information or None if not found
        """
        try:
            url = f"{BarcodeService.OPENFOODFACTS_URL}/{barcode}.json"
            response = requests.get(url, timeout=5)
            
            if response.status_code != 200:
                logger.warning(f"Open Food Facts returned status {response.status_code} for barcode {barcode}")
                return None
            
            data = response.json()
            
            if data.get('status') != 1:
                logger.info(f"Product not found in Open Food Facts: {barcode}")
                return None
            
            product = data.get('product', {})
            
            # Try to get pricing information from integrated APIs
            price = None
            # First try to get price from price-specific APIs
            price_data = BarcodeService.lookup_price(barcode)
            if price_data:
                price = price_data.get('price')
                logger.info(f"Found price for {barcode}: ${price:.2f}")
            
            # Extract relevant information
            product_info = {
                'name': (
                    product.get('product_name') or 
                    product.get('product_name_en') or 
                    f"Product {barcode}"
                ),
                'description': product.get('generic_name') or product.get('generic_name_en') or '',
                'barcode': barcode,
                'brand': product.get('brands', '').split(',')[0].strip() if product.get('brands') else '',
                'quantity': product.get('quantity', ''),
                'categories': product.get('categories', ''),
                'image_url': product.get('image_url', '') or product.get('image_front_url', ''),
                'image_small_url': product.get('image_small_url', '') or product.get('image_front_small_url', ''),
                'ingredients': product.get('ingredients_text', ''),
                'price': price,  # Will be None unless integrated with pricing API
                'nutrition': {
                    'energy': product.get('nutriments', {}).get('energy-kcal_100g'),
                    'fat': product.get('nutriments', {}).get('fat_100g'),
                    'carbohydrates': product.get('nutriments', {}).get('carbohydrates_100g'),
                    'proteins': product.get('nutriments', {}).get('proteins_100g'),
                    'salt': product.get('nutriments', {}).get('salt_100g'),
                }
            }
            
            logger.info(f"Successfully retrieved product info from Open Food Facts: {product_info['name']}")
            return product_info
            
        except requests.exceptions.Timeout:
            logger.error(f"Timeout looking up barcode {barcode} in Open Food Facts")
            return None
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error looking up barcode {barcode} in Open Food Facts: {str(e)}")
            return None
            
        except Exception as e:
            logger.error(f"Unexpected error looking up barcode {barcode}: {str(e)}")
            return None
    
    @staticmethod
    def calculate_best_before_days(external_data: Dict) -> int:
        """
        Calculate appropriate best before days based on product type and categories
        
        Args:
            external_data: Product data from external API
            
        Returns:
            Number of days, or -1 for no expiration
        """
        product_type = external_data.get('product_type', 'food')
        
        # Books and general products don't expire
        if product_type in ['book', 'general']:
            return -1
        
        # For food products, determine based on categories
        categories = external_data.get('categories', '').lower()
        
        if not categories:
            return 365  # Default 1 year for unknown food
        
        # Fresh produce and dairy
        if any(term in categories for term in ['fresh', 'produce', 'fruit', 'vegetable', 'dairy', 'milk', 'yogurt', 'cheese']):
            return 7  # 1 week
        
        # Meat and seafood
        if any(term in categories for term in ['meat', 'beef', 'chicken', 'pork', 'fish', 'seafood', 'poultry']):
            return 3  # 3 days
        
        # Frozen foods
        if any(term in categories for term in ['frozen']):
            return 180  # 6 months
        
        # Bread and bakery
        if any(term in categories for term in ['bread', 'bakery', 'pastries']):
            return 5  # 5 days
        
        # Canned goods
        if any(term in categories for term in ['canned', 'preserved', 'jarred']):
            return 730  # 2 years
        
        # Dried goods, pasta, rice
        if any(term in categories for term in ['dried', 'pasta', 'rice', 'grain', 'cereal']):
            return 365  # 1 year
        
        # Snacks and sweets
        if any(term in categories for term in ['snack', 'candy', 'chocolate', 'cookie', 'chips']):
            return 180  # 6 months
        
        # Beverages
        if any(term in categories for term in ['beverage', 'drink', 'soda', 'juice', 'water']):
            return 365  # 1 year
        
        # Condiments and sauces
        if any(term in categories for term in ['sauce', 'condiment', 'dressing', 'oil', 'vinegar']):
            return 365  # 1 year
        
        # Default for food products
        return 365  # 1 year
    
    @staticmethod
    def estimate_price(external_data: Dict) -> float:
        """
        Estimate product price based on type and available data
        Returns price from API if available, otherwise estimates based on product type
        
        Args:
            external_data: Product data from external API
            
        Returns:
            Estimated price in dollars, or 0.0 if no estimate possible
        """
        # Check if API provided a price
        api_price = external_data.get('price')
        if api_price and api_price > 0:
            logger.info(f"Using actual price from API: ${float(api_price):.2f}")
            return float(api_price)
        
        # No API price, estimate based on product type and categories
        logger.info("No API price available, estimating based on product type and categories")
        product_type = external_data.get('product_type', 'food')
        categories = external_data.get('categories', '').lower()
        
        # Books - estimate based on format
        if product_type == 'book':
            pages = external_data.get('quantity', '')
            if 'pages' in pages:
                try:
                    page_count = int(''.join(filter(str.isdigit, pages)))
                    if page_count > 500:
                        return 15.99  # Larger books
                    elif page_count > 300:
                        return 12.99  # Medium books
                    else:
                        return 9.99   # Smaller books
                except:
                    pass
            return 12.99  # Default book price
        
        # General products - hard to estimate without more data
        if product_type == 'general':
            return 0.0  # Can't reliably estimate
        
        # Food products - estimate by category
        if any(term in categories for term in ['fresh', 'produce', 'fruit', 'vegetable']):
            return 3.99  # Fresh produce
        
        if any(term in categories for term in ['meat', 'beef', 'chicken', 'pork', 'fish', 'seafood']):
            return 8.99  # Meat/seafood
        
        if any(term in categories for term in ['dairy', 'milk', 'yogurt', 'cheese']):
            return 4.99  # Dairy
        
        if any(term in categories for term in ['snack', 'candy', 'chocolate', 'cookie', 'chips']):
            return 3.49  # Snacks
        
        if any(term in categories for term in ['beverage', 'drink', 'soda', 'juice']):
            return 2.99  # Beverages
        
        if any(term in categories for term in ['bread', 'bakery']):
            return 3.99  # Bakery
        
        if any(term in categories for term in ['frozen']):
            return 5.99  # Frozen foods
        
        if any(term in categories for term in ['canned', 'preserved']):
            return 2.49  # Canned goods
        
        if any(term in categories for term in ['pasta', 'rice', 'grain', 'cereal']):
            return 3.99  # Dry goods
        
        if any(term in categories for term in ['sauce', 'condiment', 'oil']):
            return 4.49  # Condiments
        
        # Default for unknown food
        return 0.0
    
    @staticmethod
    def download_product_image(image_url: str, barcode: str) -> Optional[bytes]:
        """
        Download product image and return binary data for storage
        
        Args:
            image_url: URL of the product image
            barcode: Product barcode (used for filename)
            
        Returns:
            Binary image data or None if download failed
        """
        if not image_url:
            return None
            
        try:
            logger.info(f"Downloading image from: {image_url}")
            
            # Download the image
            response = requests.get(image_url, timeout=10, stream=True)
            
            if response.status_code != 200:
                logger.warning(f"Failed to download image from {image_url}: status {response.status_code}")
                return None
            
            # Read all binary data
            image_data = response.content
            
            if not image_data or len(image_data) == 0:
                logger.warning(f"Downloaded empty image from {image_url}")
                return None
            
            logger.info(f"Successfully downloaded image: {len(image_data)} bytes")
            return image_data
            
        except requests.exceptions.Timeout:
            logger.error(f"Timeout downloading image from {image_url}")
            return None
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error downloading image from {image_url}: {str(e)}")
            return None
            
        except Exception as e:
            logger.error(f"Unexpected error downloading image: {str(e)}")
            return None
    
    @staticmethod
    def create_grocy_product_from_external(external_data: Dict, default_location_id: int = 1, default_unit_id: int = 1) -> Tuple[Dict, Optional[bytes]]:
        """
        Convert external product data to Grocy product format
        Handles different product types (food, books, general)
        
        Args:
            external_data: Product data from external API
            default_location_id: Default storage location ID
            default_unit_id: Default quantity unit ID
            
        Returns:
            Tuple of (Dictionary formatted for Grocy API product creation, binary image data)
        """
        product_type = external_data.get('product_type', 'food')
        
        # Build product name with brand/author if available
        name = external_data['name']
        if external_data.get('brand') and external_data['brand'] not in name:
            name = f"{external_data['brand']} {name}"
        
        # Trim name to reasonable length
        if len(name) > 100:
            name = name[:97] + "..."
        
        # Build description based on product type
        description_parts = []
        
        if product_type == 'book':
            # For books, include publisher and publish date
            if external_data.get('description'):
                description_parts.append(external_data['description'])
            if external_data.get('publisher'):
                description_parts.append(f"Publisher: {external_data['publisher']}")
            if external_data.get('publish_date'):
                description_parts.append(f"Published: {external_data['publish_date']}")
            if external_data.get('quantity'):
                description_parts.append(external_data['quantity'])
        else:
            # For food and general products
            if external_data.get('description'):
                description_parts.append(external_data['description'])
            if external_data.get('quantity'):
                description_parts.append(f"Quantity: {external_data['quantity']}")
                
        if external_data.get('categories'):
            # Get first few categories
            categories = external_data['categories'].split(',')[:3] if ',' in external_data['categories'] else [external_data['categories']]
            categories_str = ', '.join([c.strip() for c in categories])
            description_parts.append(f"Categories: {categories_str}")
        
        description = ' | '.join(description_parts)
        if len(description) > 500:
            description = description[:497] + "..."
        
        # Download image if available
        image_data = None
        image_url = external_data.get('image_small_url') or external_data.get('image_url')
        if image_url:
            logger.info(f"Attempting to download image from: {image_url}")
            image_data = BarcodeService.download_product_image(image_url, external_data['barcode'])
            if image_data:
                logger.info(f"Successfully downloaded {len(image_data)} bytes of image data")
            else:
                logger.warning(f"Failed to download image from {image_url}")
        
        # Calculate appropriate best before days
        best_before_days = BarcodeService.calculate_best_before_days(external_data)
        logger.info(f"Calculated best before days for {product_type}: {best_before_days} days")
        
        # Get product price (from API if available, otherwise estimate)
        price = BarcodeService.estimate_price(external_data)
        external_data['estimated_price'] = price
        
        # Log price source
        api_price = external_data.get('price')
        if api_price and api_price > 0:
            logger.info(f"Using actual API price for {product_type}: ${price:.2f}")
        elif price > 0:
            logger.info(f"Using estimated price for {product_type}: ${price:.2f}")
        else:
            logger.info(f"No price available for {product_type}")
        
        # Grocy requires specific fields
        grocy_product = {
            'name': name,
            'description': description,
            'location_id': str(default_location_id),
            'min_stock_amount': '0',
            'qu_id_stock': str(default_unit_id),
            'qu_id_purchase': str(default_unit_id),
            'qu_id_consume': str(default_unit_id),
            'default_best_before_days': best_before_days,
        }
        
        # Add picture filename if we have image data
        if image_data:
            # Use timestamp as filename (Grocy will add .jpg)
            import time
            filename = str(int(time.time() * 1000))
            grocy_product['picture_file_name'] = filename
            logger.info(f"Set picture_file_name to: {filename}")
        
        logger.info(f"Created Grocy product data for {product_type}: {grocy_product['name']}")
        return grocy_product, image_data
    
    @staticmethod
    def lookup_price(barcode: str) -> Optional[Dict]:
        """
        Look up product price from multiple pricing APIs
        Tries Kroger, Walmart, and other price-specific sources
        
        Args:
            barcode: Product barcode (UPC/EAN)
            
        Returns:
            Dictionary with price information or None if not found
        """
        # Try Kroger API first (good for grocery items)
        kroger_price = BarcodeService.lookup_kroger_price(barcode)
        if kroger_price:
            return kroger_price
        
        # Try Walmart API
        walmart_price = BarcodeService.lookup_walmart_price(barcode)
        if walmart_price:
            return walmart_price
        
        logger.info(f"No price data found from pricing APIs for barcode {barcode}")
        return None
    
    @staticmethod
    def lookup_kroger_price(barcode: str) -> Optional[Dict]:
        """
        Look up product price from Kroger API
        Requires API key and OAuth token
        
        Args:
            barcode: Product UPC/EAN
            
        Returns:
            Dictionary with price info or None
        """
        try:
            api_key = os.environ.get('KROGER_API_KEY', '')
            access_token = os.environ.get('KROGER_ACCESS_TOKEN', '')
            
            if not api_key or not access_token:
                logger.debug("Kroger API credentials not configured, skipping")
                return None
            
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Accept': 'application/json'
            }
            
            params = {
                'filter.term': barcode,
                'filter.locationId': os.environ.get('KROGER_LOCATION_ID', '01400943')  # Default location
            }
            
            response = requests.get(
                BarcodeService.KROGER_API_URL,
                headers=headers,
                params=params,
                timeout=5
            )
            
            if response.status_code != 200:
                logger.debug(f"Kroger API returned status {response.status_code}")
                return None
            
            data = response.json()
            products = data.get('data', [])
            
            if not products:
                logger.debug(f"No products found in Kroger for barcode {barcode}")
                return None
            
            product = products[0]
            items = product.get('items', [])
            
            if items and items[0].get('price'):
                price_info = items[0]['price']
                regular_price = price_info.get('regular', 0)
                promo_price = price_info.get('promo', 0)
                
                # Use promo price if available, otherwise regular
                final_price = promo_price if promo_price > 0 else regular_price
                
                if final_price > 0:
                    logger.info(f"Found Kroger price for {barcode}: ${final_price:.2f}")
                    return {
                        'price': final_price,
                        'source': 'Kroger',
                        'currency': 'USD'
                    }
            
            return None
            
        except Exception as e:
            logger.debug(f"Error looking up Kroger price for {barcode}: {str(e)}")
            return None
    
    @staticmethod
    def lookup_walmart_price(barcode: str) -> Optional[Dict]:
        """
        Look up product price from Walmart API
        Requires API key
        
        Args:
            barcode: Product UPC
            
        Returns:
            Dictionary with price info or None
        """
        try:
            api_key = os.environ.get('WALMART_API_KEY', '')
            
            if not api_key:
                logger.debug("Walmart API key not configured, skipping")
                return None
            
            params = {
                'apiKey': api_key,
                'upc': barcode
            }
            
            response = requests.get(
                BarcodeService.WALMART_API_URL,
                params=params,
                timeout=5
            )
            
            if response.status_code != 200:
                logger.debug(f"Walmart API returned status {response.status_code}")
                return None
            
            data = response.json()
            items = data.get('items', [])
            
            if not items:
                logger.debug(f"No items found in Walmart for UPC {barcode}")
                return None
            
            item = items[0]
            price = item.get('salePrice', 0)
            
            if price > 0:
                logger.info(f"Found Walmart price for {barcode}: ${price:.2f}")
                return {
                    'price': price,
                    'source': 'Walmart',
                    'currency': 'USD'
                }
            
            return None
            
        except Exception as e:
            logger.debug(f"Error looking up Walmart price for {barcode}: {str(e)}")
            return None

