"""
Grocy API Wrapper for Modern Grocy
Handles all interactions with the Grocy REST API
"""
import requests
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class GrocyAPIException(Exception):
    """Custom exception for Grocy API errors"""
    pass


class GrocyAPI:
    """Wrapper class for Grocy REST API"""
    
    def __init__(self, base_url: str, api_key: str):
        """
        Initialize Grocy API client
        
        Args:
            base_url: Base URL of Grocy instance
            api_key: API key for authentication
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            'GROCY-API-KEY': api_key,
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict:
        """
        Make HTTP request to Grocy API
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            endpoint: API endpoint
            **kwargs: Additional arguments for requests
            
        Returns:
            JSON response as dictionary
            
        Raises:
            GrocyAPIException: If request fails
        """
        url = f"{self.base_url}/api{endpoint}"
        
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            
            if response.status_code == 204:  # No content
                return {}
            
            return response.json() if response.content else {}
        
        except requests.exceptions.RequestException as e:
            # Log response content for debugging
            error_detail = ""
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_detail = e.response.text
                    logger.error(f"API Error Response: {error_detail}")
                except:
                    pass
            
            logger.error(f"API request failed: {method} {url} - {str(e)}")
            raise GrocyAPIException(f"API request failed: {str(e)}")
    
    # Product Management
    def get_products(self) -> List[Dict]:
        """Get all products"""
        return self._make_request('GET', '/objects/products')
    
    def get_product(self, product_id: int) -> Dict:
        """Get product by ID"""
        return self._make_request('GET', f'/objects/products/{product_id}')
    
    def create_product(self, product_data: Dict) -> Dict:
        """Create new product"""
        return self._make_request('POST', '/objects/products', json=product_data)
    
    def update_product(self, product_id: int, product_data: Dict) -> Dict:
        """Update product"""
        return self._make_request('PUT', f'/objects/products/{product_id}', json=product_data)
    
    def delete_product(self, product_id: int) -> Dict:
        """Delete product"""
        return self._make_request('DELETE', f'/objects/products/{product_id}')
    
    # Stock Management
    def get_stock(self) -> List[Dict]:
        """Get all stock items"""
        return self._make_request('GET', '/stock')
    
    def get_volatile_stock(self) -> List[Dict]:
        """Get stock items that are expiring soon or expired"""
        return self._make_request('GET', '/stock/volatile')
    
    def get_stock_entries(self, product_id: Optional[int] = None) -> List[Dict]:
        """Get stock entries with detailed information"""
        if product_id:
            return self._make_request('GET', f'/stock/products/{product_id}/entries')
        return self._make_request('GET', '/stock/entries')
    
    def get_product_stock(self, product_id: int) -> Dict:
        """Get stock information for specific product"""
        return self._make_request('GET', f'/stock/products/{product_id}')
    
    def add_stock(self, product_id: int, amount: float, 
                  best_before_date: Optional[str] = None,
                  price: Optional[float] = None,
                  location_id: Optional[int] = None) -> Dict:
        """
        Add stock for a product
        
        Args:
            product_id: Product ID
            amount: Amount to add
            best_before_date: Best before date (YYYY-MM-DD)
            price: Purchase price
            location_id: Storage location ID
        """
        data = {
            'amount': amount,
            'best_before_date': best_before_date or '2999-12-31',
        }
        
        if price is not None:
            data['price'] = price
        if location_id is not None:
            data['location_id'] = location_id
            
        return self._make_request('POST', f'/stock/products/{product_id}/add', json=data)
    
    def consume_stock(self, product_id: int, amount: float,
                     spoiled: bool = False) -> Dict:
        """
        Consume/remove stock for a product
        
        Args:
            product_id: Product ID
            amount: Amount to consume
            spoiled: Whether the product is spoiled
        """
        data = {
            'amount': amount,
            'spoiled': spoiled
        }
        return self._make_request('POST', f'/stock/products/{product_id}/consume', json=data)
    
    def open_product(self, product_id: int, amount: float = 1) -> Dict:
        """
        Open/mark product as opened
        
        Args:
            product_id: Product ID
            amount: Amount to open
        """
        data = {
            'amount': amount
        }
        return self._make_request('POST', f'/stock/products/{product_id}/open', json=data)
    
    # Barcode Management
    def get_product_by_barcode(self, barcode: str) -> Dict:
        """Look up product by barcode"""
        return self._make_request('GET', f'/stock/products/by-barcode/{barcode}')
    
    def add_barcode(self, product_id: int, barcode: str) -> Dict:
        """Add barcode to product"""
        data = {
            'barcode': barcode,
            'product_id': product_id
        }
        return self._make_request('POST', '/objects/product_barcodes', json=data)
    
    def delete_barcode(self, barcode_id: int) -> Dict:
        """Delete a barcode by its ID"""
        return self._make_request('DELETE', f'/objects/product_barcodes/{barcode_id}')
    
    def upload_product_image(self, product_id: int, image_url: str, filename: str) -> Dict:
        """
        Upload product image to Grocy from external URL
        
        Args:
            product_id: Product ID
            image_url: URL of the image to download
            filename: Filename to save as in Grocy
            
        Returns:
            Response from Grocy API
        """
        try:
            # Download image from external URL
            import requests as req
            response = req.get(image_url, timeout=10)
            response.raise_for_status()
            
            # Grocy file upload endpoint
            upload_url = f"{self.base_url}/api/files/productpictures/{filename}"
            
            # Upload to Grocy - PUT request with binary data
            upload_response = req.put(
                upload_url,
                data=response.content,
                headers={
                    'GROCY-API-KEY': self.api_key,
                    'Content-Type': 'application/octet-stream'
                }
            )
            upload_response.raise_for_status()
            
            logger.info(f"Successfully uploaded image {filename} for product {product_id}")
            return {'success': True, 'filename': filename}
            
        except Exception as e:
            logger.error(f"Failed to upload product image: {str(e)}")
            # Don't raise exception - image upload failure shouldn't break product creation
            return {'success': False, 'error': str(e)}
    
    def upload_product_image_binary(self, product_id: int, image_data: bytes, filename: str) -> Dict:
        """
        Upload product image to Grocy from binary data
        
        Args:
            product_id: Product ID
            image_data: Binary image data
            filename: Filename to save as in Grocy (without extension)
            
        Returns:
            Response from Grocy API
        """
        try:
            import os
            
            # Ensure filename has .jpg extension
            if not filename.endswith('.jpg') and not filename.endswith('.jpeg'):
                filename = f"{filename}.jpg"
            
            # Path to the mounted Grocy storage
            image_path = f"/grocy-storage/data/storage/productpictures/{filename}"
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(image_path), exist_ok=True)
            
            # Write the image data directly to the file
            with open(image_path, 'wb') as f:
                f.write(image_data)
            
            logger.info(f"Successfully wrote binary image {filename} for product {product_id} to {image_path}")
            return {'success': True, 'filename': filename}
            
        except Exception as e:
            logger.error(f"Failed to upload binary product image: {str(e)}")
            # Don't raise exception - image upload failure shouldn't break product creation
            return {'success': False, 'error': str(e)}
    
    # Shopping List
    def get_shopping_list(self) -> List[Dict]:
        """Get shopping list items"""
        return self._make_request('GET', '/objects/shopping_list')
    
    def get_quantity_units(self) -> List[Dict]:
        """Get quantity units"""
        return self._make_request('GET', '/objects/quantity_units')
    
    def add_to_shopping_list(self, product_id: int, amount: float = 1,
                            note: Optional[str] = None) -> Dict:
        """Add item to shopping list"""
        data = {
            'product_id': product_id,
            'amount': amount
        }
        if note:
            data['note'] = note
            
        return self._make_request('POST', '/stock/shoppinglist/add-product', json=data)
    
    def remove_from_shopping_list(self, item_id: int) -> Dict:
        """Remove item from shopping list"""
        return self._make_request('DELETE', f'/objects/shopping_list/{item_id}')
    
    def clear_shopping_list(self) -> Dict:
        """Clear all items from shopping list"""
        return self._make_request('POST', '/stock/shoppinglist/clear')
    
    # Locations
    def get_locations(self) -> List[Dict]:
        """Get all storage locations"""
        return self._make_request('GET', '/objects/locations')
    
    def get_location(self, location_id: int) -> Dict:
        """Get location by ID"""
        return self._make_request('GET', f'/objects/locations/{location_id}')
    
    def create_location(self, location_data: Dict) -> Dict:
        """Create new location"""
        return self._make_request('POST', '/objects/locations', json=location_data)
    
    def update_location(self, location_id: int, location_data: Dict) -> Dict:
        """Update location"""
        return self._make_request('PUT', f'/objects/locations/{location_id}', json=location_data)
    
    def delete_location(self, location_id: int) -> Dict:
        """Delete location"""
        return self._make_request('DELETE', f'/objects/locations/{location_id}')
    
    # User Management
    def get_users(self) -> List[Dict]:
        """Get all users"""
        return self._make_request('GET', '/users')
    
    def get_user(self, user_id: int) -> Dict:
        """Get user by ID"""
        return self._make_request('GET', f'/users/{user_id}')
    
    # Categories
    def get_product_groups(self) -> List[Dict]:
        """Get all product groups/categories"""
        return self._make_request('GET', '/objects/product_groups')
    
    # System
    def get_system_info(self) -> Dict:
        """Get Grocy system information"""
        return self._make_request('GET', '/system/info')
    
    def health_check(self) -> bool:
        """
        Check if Grocy API is accessible
        
        Returns:
            True if API is accessible, False otherwise
        """
        try:
            self.get_system_info()
            return True
        except GrocyAPIException:
            return False
