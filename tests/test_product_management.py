"""
Tests for Product Management CRUD Operations
"""
import pytest
from app import create_app


@pytest.fixture
def client():
    """Create test client"""
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


class TestProductManagementPage:
    """Test product management page rendering"""
    
    def test_products_page_loads(self, client):
        """Test that products page loads successfully"""
        response = client.get('/products')
        assert response.status_code == 200
        assert b'Product Management' in response.data
    
    def test_products_page_has_form(self, client):
        """Test that products page has the form elements"""
        response = client.get('/products')
        assert b'productName' in response.data
        assert b'productDescription' in response.data
        assert b'Save Product' in response.data


class TestProductCRUD:
    """Test Product CRUD operations"""
    
    def test_get_all_products(self, client):
        """Test getting all products"""
        response = client.get('/api/products')
        assert response.status_code == 200
        assert isinstance(response.json, list)
    
    def test_create_product(self, client):
        """Test creating a new product"""
        product_data = {
            'name': 'Test Product',
            'description': 'Test Description',
            'qu_id_stock': 2,  # Piece
            'qu_id_purchase': 2,
            'min_stock_amount': 5,
            'default_best_before_days': 30
        }
        
        response = client.post(
            '/api/products',
            json=product_data,
            content_type='application/json'
        )
        
        assert response.status_code == 201
        assert 'id' in response.json
        
        # Store product ID for cleanup
        return response.json['id']
    
    def test_get_single_product(self, client):
        """Test getting a single product"""
        # First create a product
        product_data = {
            'name': 'Single Product Test',
            'description': 'Test',
            'qu_id_stock': 2,
            'qu_id_purchase': 2
        }
        
        create_response = client.post('/api/products', json=product_data)
        product_id = create_response.json['id']
        
        # Then get it
        response = client.get(f'/api/products/{product_id}')
        assert response.status_code == 200
        assert response.json['name'] == 'Single Product Test'
        
        # Cleanup
        client.delete(f'/api/products/{product_id}')
    
    def test_update_product(self, client):
        """Test updating a product"""
        # First create a product
        product_data = {
            'name': 'Original Name',
            'qu_id_stock': 2,
            'qu_id_purchase': 2
        }
        
        create_response = client.post('/api/products', json=product_data)
        product_id = create_response.json['id']
        
        # Update it
        update_data = {
            'name': 'Updated Name',
            'description': 'Updated Description',
            'qu_id_stock': 2,
            'qu_id_purchase': 2
        }
        
        response = client.put(
            f'/api/products/{product_id}',
            json=update_data,
            content_type='application/json'
        )
        
        assert response.status_code == 200
        
        # Verify the update
        get_response = client.get(f'/api/products/{product_id}')
        assert get_response.json['name'] == 'Updated Name'
        assert get_response.json['description'] == 'Updated Description'
        
        # Cleanup
        client.delete(f'/api/products/{product_id}')
    
    def test_delete_product(self, client):
        """Test deleting a product"""
        # First create a product
        product_data = {
            'name': 'Product to Delete',
            'qu_id_stock': 2,
            'qu_id_purchase': 2
        }
        
        create_response = client.post('/api/products', json=product_data)
        product_id = create_response.json['id']
        
        # Delete it
        response = client.delete(f'/api/products/{product_id}')
        assert response.status_code == 200
        
        # Verify it's gone
        get_response = client.get(f'/api/products/{product_id}')
        assert get_response.status_code == 404
    
    def test_create_product_validation(self, client):
        """Test product creation with missing required fields"""
        # Missing required field (name)
        product_data = {
            'description': 'Test without name'
        }
        
        response = client.post('/api/products', json=product_data)
        # Should fail with 400 or 500
        assert response.status_code in [400, 500]


class TestReferenceDataEndpoints:
    """Test endpoints for reference data (locations, units, groups)"""
    
    def test_get_locations(self, client):
        """Test getting locations"""
        response = client.get('/api/locations')
        assert response.status_code == 200
        assert isinstance(response.json, list)
    
    def test_get_quantity_units(self, client):
        """Test getting quantity units"""
        response = client.get('/api/quantity-units')
        assert response.status_code == 200
        assert isinstance(response.json, list)
        
        # Verify structure
        if len(response.json) > 0:
            unit = response.json[0]
            assert 'id' in unit
            assert 'name' in unit
    
    def test_get_product_groups(self, client):
        """Test getting product groups"""
        response = client.get('/api/product-groups')
        assert response.status_code == 200
        assert isinstance(response.json, list)


class TestProductManagementIntegration:
    """Integration tests for complete workflows"""
    
    def test_complete_product_lifecycle(self, client):
        """Test creating, updating, and deleting a product"""
        # 1. Create product
        create_data = {
            'name': 'Lifecycle Test Product',
            'description': 'Testing complete lifecycle',
            'qu_id_stock': 2,
            'qu_id_purchase': 2,
            'min_stock_amount': 10,
            'default_best_before_days': 60
        }
        
        create_response = client.post('/api/products', json=create_data)
        assert create_response.status_code == 201
        product_id = create_response.json['id']
        
        # 2. Verify it exists
        get_response = client.get(f'/api/products/{product_id}')
        assert get_response.status_code == 200
        assert get_response.json['name'] == 'Lifecycle Test Product'
        
        # 3. Update it
        update_data = {
            'name': 'Updated Lifecycle Product',
            'description': 'Updated in lifecycle test',
            'qu_id_stock': 2,
            'qu_id_purchase': 2,
            'min_stock_amount': 15
        }
        
        update_response = client.put(
            f'/api/products/{product_id}',
            json=update_data
        )
        assert update_response.status_code == 200
        
        # 4. Verify update
        get_response2 = client.get(f'/api/products/{product_id}')
        assert get_response2.json['name'] == 'Updated Lifecycle Product'
        assert get_response2.json['min_stock_amount'] == '15'
        
        # 5. Delete it
        delete_response = client.delete(f'/api/products/{product_id}')
        assert delete_response.status_code == 200
        
        # 6. Verify deletion
        get_response3 = client.get(f'/api/products/{product_id}')
        assert get_response3.status_code == 404
    
    def test_create_multiple_products(self, client):
        """Test creating multiple products"""
        products = [
            {'name': 'Product 1', 'qu_id_stock': 2, 'qu_id_purchase': 2},
            {'name': 'Product 2', 'qu_id_stock': 2, 'qu_id_purchase': 2},
            {'name': 'Product 3', 'qu_id_stock': 3, 'qu_id_purchase': 3}
        ]
        
        created_ids = []
        
        for product_data in products:
            response = client.post('/api/products', json=product_data)
            assert response.status_code == 201
            created_ids.append(response.json['id'])
        
        # Verify all exist
        get_all_response = client.get('/api/products')
        all_products = get_all_response.json
        product_names = [p['name'] for p in all_products]
        
        assert 'Product 1' in product_names
        assert 'Product 2' in product_names
        assert 'Product 3' in product_names
        
        # Cleanup
        for product_id in created_ids:
            client.delete(f'/api/products/{product_id}')


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
