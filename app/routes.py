"""
Routes for Modern Grocy Flask Application
"""
from flask import Blueprint, render_template, request, jsonify, current_app, session, redirect, url_for
from functools import wraps
from app.grocy_api import GrocyAPI, GrocyAPIException
from app.barcode_service import BarcodeService
import logging

logger = logging.getLogger(__name__)

main_bp = Blueprint('main', __name__)


def get_grocy_api():
    """Get configured Grocy API instance"""
    return GrocyAPI(
        current_app.config['GROCY_URL'],
        current_app.config['GROCY_API_KEY']
    )


def login_required(f):
    """Decorator to require login for routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('main.login'))
        return f(*args, **kwargs)
    return decorated_function


@main_bp.route('/login')
def login():
    """Login page"""
    return render_template('login.html')


@main_bp.route('/')
@login_required
def index():
    """Main landing page - detects device and renders appropriate view"""
    user_agent = request.headers.get('User-Agent', '').lower()
    
    # Simple device detection
    if 'mobile' in user_agent or 'android' in user_agent or 'iphone' in user_agent:
        view = 'mobile'
    elif 'tablet' in user_agent or 'ipad' in user_agent:
        view = 'tablet'
    else:
        view = 'desktop'
    
    # Check for appliance parameter
    if request.args.get('appliance') == 'true':
        view = 'appliance'
    
    return render_template(f'{view}.html', view=view)


@main_bp.route('/health')
def health():
    """Health check endpoint"""
    try:
        api = get_grocy_api()
        grocy_healthy = api.health_check()
        
        return jsonify({
            'status': 'healthy' if grocy_healthy else 'degraded',
            'grocy_connected': grocy_healthy
        }), 200 if grocy_healthy else 503
    
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 503


# ============================================================================
# Authentication Routes
# ============================================================================

@main_bp.route('/api/auth/login', methods=['POST'])
def auth_login():
    """Handle user login"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        location_id = data.get('location_id')
        
        if not user_id or not location_id:
            return jsonify({'error': 'User ID and Location ID required'}), 400
        
        # Verify user exists
        api = get_grocy_api()
        users = api.get_users()
        user = next((u for u in users if u['id'] == user_id), None)
        
        if not user:
            return jsonify({'error': 'Invalid user'}), 401
        
        # Verify location exists
        locations = api.get_locations()
        location = next((l for l in locations if l['id'] == location_id), None)
        
        if not location:
            return jsonify({'error': 'Invalid location'}), 401
        
        # Store in session
        session['user_id'] = user_id
        session['user_name'] = user.get('display_name') or user.get('username')
        session['location_id'] = location_id
        session['location_name'] = location.get('name')
        session.permanent = data.get('remember', False)
        
        return jsonify({
            'success': True,
            'user_id': user_id,
            'user_name': session['user_name'],
            'location_id': location_id,
            'location_name': location['name']
        })
    
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@main_bp.route('/api/auth/logout', methods=['POST'])
def auth_logout():
    """Handle user logout"""
    session.clear()
    return jsonify({'success': True})


@main_bp.route('/api/auth/current', methods=['GET'])
def auth_current():
    """Get current user info"""
    if 'user_id' not in session:
        return jsonify({'authenticated': False}), 401
    
    return jsonify({
        'authenticated': True,
        'user_id': session.get('user_id'),
        'user_name': session.get('user_name'),
        'location_id': session.get('location_id'),
        'location_name': session.get('location_name')
    })


@main_bp.route('/api/users', methods=['GET'])
def get_users():
    """Get all users from Grocy"""
    try:
        api = get_grocy_api()
        users = api.get_users()
        return jsonify(users)
    except Exception as e:
        logger.error(f"Error getting users: {str(e)}")
        return jsonify({'error': str(e)}), 500


# ============================================================================
# Location Management Routes
# ============================================================================

@main_bp.route('/locations')
@login_required
def locations_page():
    """Location management page"""
    return render_template('locations.html')


@main_bp.route('/api/locations', methods=['GET'])
def get_locations():
    """Get all locations from Grocy"""
    try:
        api = get_grocy_api()
        locations = api.get_locations()
        return jsonify(locations)
    except Exception as e:
        logger.error(f"Error getting locations: {str(e)}")
        return jsonify({'error': str(e)}), 500


@main_bp.route('/api/locations/hierarchy', methods=['GET'])
def get_locations_hierarchy():
    """Get locations with hierarchy information"""
    try:
        api = get_grocy_api()
        locations = api.get_locations()
        
        # Build hierarchy - use string keys for consistency
        hierarchy = {}
        for loc in locations:
            parent_id = str(loc.get('parent_id')) if loc.get('parent_id') else 'root'
            if parent_id not in hierarchy:
                hierarchy[parent_id] = []
            hierarchy[parent_id].append(loc['id'])
        
        return jsonify({
            'locations': locations,
            'hierarchy': hierarchy
        })
    except Exception as e:
        logger.error(f"Error getting location hierarchy: {str(e)}")
        return jsonify({'error': str(e)}), 500


@main_bp.route('/api/locations', methods=['POST'])
@login_required
def create_location():
    """Create a new location"""
    try:
        data = request.get_json()
        api = get_grocy_api()
        
        location_data = {
            'name': data.get('name'),
            'description': data.get('description') if data.get('description') else None,
            'is_freezer': data.get('is_freezer', 0),
            'active': 1
        }
        
        # Only include parent_id if provided
        if data.get('parent_id'):
            location_data['parent_id'] = data.get('parent_id')
        
        result = api.create_location(location_data)
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Error creating location: {str(e)}")
        return jsonify({'error': str(e)}), 500


@main_bp.route('/api/locations/<int:location_id>', methods=['PUT'])
@login_required
def update_location(location_id):
    """Update a location"""
    try:
        data = request.get_json()
        api = get_grocy_api()
        
        location_data = {
            'name': data.get('name'),
            'description': data.get('description') if data.get('description') else None,
            'is_freezer': data.get('is_freezer', 0),
            'active': 1
        }
        
        # Only include parent_id if provided
        if data.get('parent_id'):
            location_data['parent_id'] = data.get('parent_id')
        
        result = api.update_location(location_id, location_data)
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Error updating location: {str(e)}")
        return jsonify({'error': str(e)}), 500


@main_bp.route('/api/locations/<int:location_id>', methods=['DELETE'])
@login_required
def delete_location(location_id):
    """Delete a location and its children"""
    try:
        api = get_grocy_api()
        
        # Get all locations to find children
        locations = api.get_locations()
        
        def get_descendants(parent_id):
            """Recursively get all descendant location IDs"""
            children = [loc['id'] for loc in locations if loc.get('parent_id') == parent_id]
            descendants = children.copy()
            for child_id in children:
                descendants.extend(get_descendants(child_id))
            return descendants
        
        # Delete all descendants first
        descendants = get_descendants(location_id)
        for desc_id in descendants:
            api.delete_location(desc_id)
        
        # Delete the location itself
        result = api.delete_location(location_id)
        return jsonify({'success': True, 'deleted_count': len(descendants) + 1})
    
    except Exception as e:
        logger.error(f"Error deleting location: {str(e)}")
        return jsonify({'error': str(e)}), 500


@main_bp.route('/api/products', methods=['GET'])
def get_products():
    """Get all products"""
    try:
        api = get_grocy_api()
        products = api.get_products()
        return jsonify(products)
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 500


@main_bp.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """Get specific product"""
    try:
        api = get_grocy_api()
        product = api.get_product(product_id)
        return jsonify(product)
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 404


@main_bp.route('/products')
@login_required
def products_page():
    """Product management page"""
    return render_template('products.html')


@main_bp.route('/barcode')
@login_required
def barcode_page():
    """Barcode scanner page"""
    return render_template('barcode.html')


@main_bp.route('/inventory')
@login_required
def inventory_page():
    """Inventory overview page showing current stock and expiring items"""
    return render_template('inventory.html')


@main_bp.route('/api/products', methods=['POST'])
def create_product():
    """Create new product"""
    try:
        api = get_grocy_api()
        data = request.get_json()
        
        # Extract base64 image if present
        picture_base64 = data.pop('picture_base64', None)
        
        product = api.create_product(data)
        product_id = product.get('created_object_id')
        
        # Upload base64 image if provided
        if picture_base64 and product_id and data.get('picture_file_name'):
            try:
                import base64
                # Remove data:image/xxx;base64, prefix
                if ',' in picture_base64:
                    picture_base64 = picture_base64.split(',')[1]
                
                image_data = base64.b64decode(picture_base64)
                
                # Upload to Grocy
                result = api.upload_product_image_binary(product_id, image_data, data['picture_file_name'])
                logger.info(f"Uploaded base64 image for product {product_id}: {result}")
                
                # Refetch the product to get complete data with picture_file_name
                full_product = api.get_product(product_id)
                # Keep the created_object_id from original response
                full_product['created_object_id'] = product_id
                product = full_product
            except Exception as img_error:
                logger.warning(f"Failed to upload base64 image: {str(img_error)}")
        
        return jsonify(product), 201
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 400


@main_bp.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    """Update product"""
    try:
        api = get_grocy_api()
        data = request.get_json()
        
        # Extract base64 image if present
        picture_base64 = data.pop('picture_base64', None)
        
        product = api.update_product(product_id, data)
        
        # Upload base64 image if provided
        if picture_base64 and data.get('picture_file_name'):
            try:
                import base64
                # Remove data:image/xxx;base64, prefix
                if ',' in picture_base64:
                    picture_base64 = picture_base64.split(',')[1]
                
                image_data = base64.b64decode(picture_base64)
                
                # Upload to Grocy
                result = api.upload_product_image_binary(product_id, image_data, data['picture_file_name'])
                logger.info(f"Uploaded base64 image for product {product_id}: {result}")
                
                # Refetch the product to get updated data with picture_file_name
                product = api.get_product(product_id)
            except Exception as img_error:
                logger.warning(f"Failed to upload base64 image: {str(img_error)}")
        
        return jsonify(product), 200
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 400


@main_bp.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    """Delete product"""
    try:
        api = get_grocy_api()
        api.delete_product(product_id)
        return jsonify({'message': 'Product deleted successfully'}), 200
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 400


@main_bp.route('/api/stock', methods=['GET'])
def get_stock():
    """Get all stock items"""
    try:
        api = get_grocy_api()
        stock = api.get_stock()
        return jsonify(stock)
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 500


@main_bp.route('/api/inventory/stock', methods=['GET'])
def get_inventory_stock():
    """Get current stock inventory with product details"""
    try:
        api = get_grocy_api()
        
        # Get stock overview
        stock = api.get_stock()
        
        return jsonify(stock)
    except Exception as e:
        logger.error(f"Error fetching stock: {str(e)}")
        return jsonify({'error': str(e)}), 500


@main_bp.route('/api/inventory/volatile', methods=['GET'])
def get_volatile_stock():
    """Get items that are expiring soon or expired"""
    try:
        api = get_grocy_api()
        
        # Get volatile stock
        volatile = api.get_volatile_stock()
        
        return jsonify(volatile)
    except Exception as e:
        logger.error(f"Error fetching volatile stock: {str(e)}")
        return jsonify({'error': str(e)}), 500


@main_bp.route('/api/stock/<int:product_id>/add', methods=['POST'])
def add_stock(product_id):
    """Add stock for a product"""
    try:
        api = get_grocy_api()
        data = request.get_json()
        
        result = api.add_stock(
            product_id=product_id,
            amount=data.get('amount', 1),
            best_before_date=data.get('best_before_date'),
            price=data.get('price'),
            location_id=data.get('location_id')
        )
        
        return jsonify(result), 200
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 400


@main_bp.route('/api/stock/<int:product_id>/consume', methods=['POST'])
def consume_stock(product_id):
    """Consume/remove stock for a product"""
    try:
        api = get_grocy_api()
        data = request.get_json()
        
        result = api.consume_stock(
            product_id=product_id,
            amount=data.get('amount', 1),
            spoiled=data.get('spoiled', False)
        )
        
        return jsonify(result), 200
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 400


@main_bp.route('/api/stock/<int:product_id>/open', methods=['POST'])
def open_product(product_id):
    """Open/mark product as opened"""
    try:
        api = get_grocy_api()
        data = request.get_json()
        
        result = api.open_product(
            product_id=product_id,
            amount=data.get('amount', 1)
        )
        
        return jsonify(result), 200
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 400


@main_bp.route('/api/barcode/manual', methods=['POST'])
def create_product_manually():
    """
    Create a new product manually with user-provided data
    Request body should contain: barcode, name, best_before_days (optional), price (optional)
    """
    try:
        data = request.get_json()
        barcode = data.get('barcode')
        name = data.get('name', '').strip()
        best_before_days = data.get('best_before_days')
        price = data.get('price')
        
        if not barcode:
            return jsonify({'error': 'Barcode is required'}), 400
        
        if not name:
            return jsonify({'error': 'Product name is required'}), 400
        
        # Parse best before days and price
        try:
            best_before_days = int(best_before_days) if best_before_days is not None else -1
        except (ValueError, TypeError):
            best_before_days = -1
        
        try:
            price = float(price) if price is not None else 0.0
        except (ValueError, TypeError):
            price = 0.0
        
        # Get default location and unit IDs from configuration
        api = GrocyAPI()
        system_config = api.get_system_config()
        default_location_id = system_config.get('STOCK', {}).get('DEFAULT_PURCHASE_LOCATION_ID', 1)
        default_unit_id = 1  # Default to pieces
        
        # Create product data
        grocy_product_data = {
            'name': name,
            'description': f'Manually created product for barcode {barcode}',
            'location_id': default_location_id,
            'qu_id_purchase': default_unit_id,
            'qu_id_stock': default_unit_id,
            'qu_id_consume': default_unit_id,
            'min_stock_amount': 0,
            'default_best_before_days': best_before_days
        }
        
        # Create the product
        new_product = api.create_product(grocy_product_data)
        product_id = new_product['created_object_id']
        
        # Add barcode to product
        api.add_barcode(product_id, barcode)
        
        # Get the created product
        product = api.get_product(product_id)
        
        logger.info(f"Manually created product {product_id} for barcode {barcode}: {name}")
        
        return jsonify({
            'product': product,
            'auto_created': True,
            'estimated_price': price,
            'external_data': {
                'source': 'Manual Entry',
                'manual_entry': True,
                'best_before_days': best_before_days,
                'estimated_price': price
            }
        }), 201
        
    except GrocyAPIException as e:
        logger.error(f"Error creating product manually: {str(e)}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Unexpected error creating product manually: {str(e)}")
        return jsonify({'error': 'Failed to create product'}), 500


@main_bp.route('/api/barcode/<barcode>', methods=['GET'])
def lookup_barcode(barcode):
    """
    Look up product by barcode
    If not found in Grocy, attempts to fetch from Open Food Facts and create product
    """
    try:
        api = get_grocy_api()
        
        # Try to find product in Grocy
        try:
            product = api.get_product_by_barcode(barcode)
            return jsonify(product)
        except GrocyAPIException:
            # Product not found in Grocy, try external API
            logger.info(f"Barcode {barcode} not found in Grocy, checking external API")
            
            # Get first available location and quantity unit for defaults
            try:
                locations = api.get_locations()
                quantity_units = api._make_request('GET', '/objects/quantity_units')
                default_location_id = locations[0]['id'] if locations else 1
                default_unit_id = quantity_units[0]['id'] if quantity_units else 1
            except Exception as e:
                logger.warning(f"Could not fetch default location/unit: {e}")
                default_location_id = 1
                default_unit_id = 1
            
            # Look up barcode in Open Food Facts
            external_data = BarcodeService.lookup_barcode(barcode)
            
            # Check if manual entry is required (no product name found)
            if external_data and external_data.get('manual_entry_required'):
                logger.info(f"Manual entry required for barcode {barcode}")
                return jsonify({
                    'manual_entry_required': True,
                    'barcode': barcode,
                    'message': 'Product not found in any database. Please enter product details manually.'
                }), 200
            
            image_url = None
            source = 'Manual Entry'
            image_data = None
            
            if external_data:
                # Create product from external data
                logger.info(f"Creating new product from external data: {external_data['name']}")
                grocy_product_data, image_data = BarcodeService.create_grocy_product_from_external(
                    external_data, 
                    default_location_id=default_location_id,
                    default_unit_id=default_unit_id
                )
                source = external_data.get('product_type', 'external_api').title() + ' API'
            else:
                # External API didn't have data, create basic product
                logger.info(f"External API returned no data for {barcode}, creating basic product")
                grocy_product_data = {
                    'name': f'Product {barcode}',
                    'description': f'Auto-created product for barcode {barcode}. Please update product details.',
                    'location_id': default_location_id,
                    'qu_id_purchase': default_unit_id,
                    'qu_id_stock': default_unit_id,
                    'qu_id_consume': default_unit_id,
                    'min_stock_amount': 0,
                    'default_best_before_days': 0
                }
                source = 'Basic Auto-Create'
            
            # Create the product
            new_product = api.create_product(grocy_product_data)
            product_id = new_product['created_object_id']
            
            # Add barcode to product
            api.add_barcode(product_id, barcode)
            
            # Upload product image to Grocy if available
            if image_data and grocy_product_data.get('picture_file_name'):
                try:
                    logger.info(f"Uploading {len(image_data)} bytes of image data for product {product_id}")
                    result = api.upload_product_image_binary(product_id, image_data, grocy_product_data['picture_file_name'])
                    logger.info(f"Successfully uploaded product image: {result}")
                except Exception as img_error:
                    logger.error(f"Failed to upload product image: {str(img_error)}")
            
            # Fetch complete product info with stock
            product = api.get_product_by_barcode(barcode)
            
            # Add flag to indicate this was auto-created
            product['auto_created'] = True
            product['external_data'] = {
                'source': source,
                'brand': external_data.get('brand', '') if external_data else '',
                'image_url': external_data.get('image_url', '') if external_data else '',
                'image_small_url': external_data.get('image_small_url', '') if external_data else '',
                'categories': external_data.get('categories', '') if external_data else '',
                'estimated_price': external_data.get('estimated_price', 0.0) if external_data else 0.0,
                'barcode': barcode,
                'has_image': bool(grocy_product_data.get('picture_file_name')),
                'needs_review': not bool(external_data)  # Flag products that need manual review
            }
            
            logger.info(f"Successfully created product {product_id} with barcode {barcode} from {source}")
            return jsonify(product)
    
    except Exception as e:
        logger.error(f"Error in barcode lookup: {str(e)}")
        return jsonify({'error': 'Internal server error', 'message': str(e)}), 500


@main_bp.route('/api/shopping-list', methods=['GET'])
def get_shopping_list():
    """Get shopping list"""
    try:
        api = get_grocy_api()
        shopping_list = api.get_shopping_list()
        return jsonify(shopping_list)
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 500


@main_bp.route('/api/shopping-list/add', methods=['POST'])
def add_to_shopping_list():
    """Add item to shopping list"""
    try:
        api = get_grocy_api()
        data = request.get_json()
        
        result = api.add_to_shopping_list(
            product_id=data.get('product_id'),
            amount=data.get('amount', 1),
            note=data.get('note')
        )
        
        return jsonify(result), 201
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 400


@main_bp.route('/api/quantity-units', methods=['GET'])
def get_quantity_units():
    """Get all quantity units"""
    try:
        api = get_grocy_api()
        units = api._make_request('GET', '/objects/quantity_units')
        return jsonify(units)
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 500


@main_bp.route('/api/product-groups', methods=['GET'])
def get_product_groups():
    """Get all product groups"""
    try:
        api = get_grocy_api()
        groups = api.get_product_groups()
        return jsonify(groups)
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 500


@main_bp.route('/api/barcodes', methods=['POST'])
def add_barcode():
    """Add barcode to product"""
    try:
        api = get_grocy_api()
        data = request.get_json()
        
        result = api.add_barcode(
            product_id=data.get('product_id'),
            barcode=data.get('barcode')
        )
        
        return jsonify(result), 201
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 400


@main_bp.route('/api/barcodes/<int:barcode_id>', methods=['DELETE'])
def delete_barcode(barcode_id):
    """Delete a barcode"""
    try:
        api = get_grocy_api()
        result = api.delete_barcode(barcode_id)
        return jsonify(result), 200
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 400


@main_bp.route('/api/products/<int:product_id>/barcodes', methods=['GET'])
def get_product_barcodes(product_id):
    """Get all barcodes for a product"""
    try:
        api = get_grocy_api()
        # Get all barcodes and filter by product_id
        all_barcodes = api._make_request('GET', '/objects/product_barcodes')
        # Compare as integers since Grocy returns product_id as int
        product_barcodes = [b for b in all_barcodes if int(b.get('product_id', 0)) == product_id]
        return jsonify(product_barcodes)
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 500


@main_bp.route('/api/categories', methods=['GET'])
def get_categories():
    """Get all product categories"""
    try:
        api = get_grocy_api()
        categories = api.get_product_groups()
        return jsonify(categories)
    
    except GrocyAPIException as e:
        return jsonify({'error': str(e)}), 500


@main_bp.route('/api/productimages/<filename>')
def get_product_image(filename):
    """Serve product images from Grocy storage directory"""
    try:
        import os
        from flask import send_file
        
        # Sanitize filename
        filename = os.path.basename(filename)
        if not filename.endswith('.jpg') and not filename.endswith('.jpeg'):
            filename = f"{filename}.jpg"
        
        # Path to the mounted Grocy storage
        image_path = f"/grocy-storage/data/storage/productpictures/{filename}"
        
        if not os.path.exists(image_path):
            logger.warning(f"Product image not found: {image_path}")
            return jsonify({'error': 'Image not found'}), 404
        
        # Serve the file
        return send_file(image_path, mimetype='image/jpeg')
    
    except Exception as e:
        logger.error(f"Error serving product image: {str(e)}")
        return jsonify({'error': str(e)}), 500


@main_bp.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Not found'}), 404


@main_bp.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500
