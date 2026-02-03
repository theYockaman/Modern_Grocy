"""
Tests for Flask routes
"""
import pytest
from unittest.mock import patch, Mock
from app import create_app
from app.grocy_api import GrocyAPIException


@pytest.fixture
def app():
    """Create test Flask app"""
    app = create_app()
    app.config['TESTING'] = True
    app.config['GROCY_URL'] = 'http://test-grocy.com'
    app.config['GROCY_API_KEY'] = 'test-key'
    return app


@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()


class TestRoutes:
    """Test Flask routes"""
    
    def test_index(self, client):
        """Test index route"""
        response = client.get('/')
        assert response.status_code == 200
        assert b'Modern Grocy' in response.data
    
    def test_index_mobile_detection(self, client):
        """Test mobile device detection"""
        response = client.get('/', headers={'User-Agent': 'iPhone'})
        assert response.status_code == 200
        assert b'mobile-view' in response.data
    
    def test_index_appliance_mode(self, client):
        """Test appliance mode parameter"""
        response = client.get('/?appliance=true')
        assert response.status_code == 200
        assert b'appliance-view' in response.data
    
    @patch('app.routes.GrocyAPI')
    def test_health_endpoint_healthy(self, mock_api, client):
        """Test health endpoint when healthy"""
        mock_instance = Mock()
        mock_instance.health_check.return_value = True
        mock_api.return_value = mock_instance
        
        response = client.get('/health')
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'healthy'
        assert data['grocy_connected'] is True
    
    @patch('app.routes.GrocyAPI')
    def test_health_endpoint_unhealthy(self, mock_api, client):
        """Test health endpoint when unhealthy"""
        mock_instance = Mock()
        mock_instance.health_check.return_value = False
        mock_api.return_value = mock_instance
        
        response = client.get('/health')
        assert response.status_code == 503
        data = response.get_json()
        assert data['status'] == 'degraded'
    
    @patch('app.routes.GrocyAPI')
    def test_get_products(self, mock_api, client):
        """Test get products endpoint"""
        mock_instance = Mock()
        mock_instance.get_products.return_value = [
            {'id': 1, 'name': 'Product 1'},
            {'id': 2, 'name': 'Product 2'}
        ]
        mock_api.return_value = mock_instance
        
        response = client.get('/api/products')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 2
        assert data[0]['name'] == 'Product 1'
    
    @patch('app.routes.GrocyAPI')
    def test_get_products_error(self, mock_api, client):
        """Test get products error handling"""
        mock_instance = Mock()
        mock_instance.get_products.side_effect = GrocyAPIException('API Error')
        mock_api.return_value = mock_instance
        
        response = client.get('/api/products')
        assert response.status_code == 500
        data = response.get_json()
        assert 'error' in data
    
    @patch('app.routes.GrocyAPI')
    def test_get_product(self, mock_api, client):
        """Test get single product endpoint"""
        mock_instance = Mock()
        mock_instance.get_product.return_value = {'id': 1, 'name': 'Product 1'}
        mock_api.return_value = mock_instance
        
        response = client.get('/api/products/1')
        assert response.status_code == 200
        data = response.get_json()
        assert data['name'] == 'Product 1'
    
    @patch('app.routes.GrocyAPI')
    def test_create_product(self, mock_api, client):
        """Test create product endpoint"""
        mock_instance = Mock()
        mock_instance.create_product.return_value = {'id': 3, 'name': 'New Product'}
        mock_api.return_value = mock_instance
        
        response = client.post('/api/products', 
                              json={'name': 'New Product'},
                              content_type='application/json')
        assert response.status_code == 201
        data = response.get_json()
        assert data['name'] == 'New Product'
    
    @patch('app.routes.GrocyAPI')
    def test_get_stock(self, mock_api, client):
        """Test get stock endpoint"""
        mock_instance = Mock()
        mock_instance.get_stock.return_value = [
            {'product_id': 1, 'amount': 10}
        ]
        mock_api.return_value = mock_instance
        
        response = client.get('/api/stock')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
    
    @patch('app.routes.GrocyAPI')
    def test_add_stock(self, mock_api, client):
        """Test add stock endpoint"""
        mock_instance = Mock()
        mock_instance.add_stock.return_value = {'success': True}
        mock_api.return_value = mock_instance
        
        response = client.post('/api/stock/1/add',
                              json={'amount': 5},
                              content_type='application/json')
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
    
    @patch('app.routes.GrocyAPI')
    def test_consume_stock(self, mock_api, client):
        """Test consume stock endpoint"""
        mock_instance = Mock()
        mock_instance.consume_stock.return_value = {'success': True}
        mock_api.return_value = mock_instance
        
        response = client.post('/api/stock/1/consume',
                              json={'amount': 2},
                              content_type='application/json')
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
    
    @patch('app.routes.GrocyAPI')
    def test_lookup_barcode(self, mock_api, client):
        """Test barcode lookup endpoint"""
        mock_instance = Mock()
        mock_instance.get_product_by_barcode.return_value = {'id': 1, 'name': 'Product 1'}
        mock_api.return_value = mock_instance
        
        response = client.get('/api/barcode/123456789')
        assert response.status_code == 200
        data = response.get_json()
        assert data['name'] == 'Product 1'
    
    @patch('app.routes.GrocyAPI')
    def test_get_shopping_list(self, mock_api, client):
        """Test get shopping list endpoint"""
        mock_instance = Mock()
        mock_instance.get_shopping_list.return_value = [
            {'id': 1, 'product_id': 1}
        ]
        mock_api.return_value = mock_instance
        
        response = client.get('/api/shopping-list')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
    
    @patch('app.routes.GrocyAPI')
    def test_add_to_shopping_list(self, mock_api, client):
        """Test add to shopping list endpoint"""
        mock_instance = Mock()
        mock_instance.add_to_shopping_list.return_value = {'success': True}
        mock_api.return_value = mock_instance
        
        response = client.post('/api/shopping-list/add',
                              json={'product_id': 1, 'amount': 1},
                              content_type='application/json')
        assert response.status_code == 201
        data = response.get_json()
        assert data['success'] is True
    
    @patch('app.routes.GrocyAPI')
    def test_get_locations(self, mock_api, client):
        """Test get locations endpoint"""
        mock_instance = Mock()
        mock_instance.get_locations.return_value = [
            {'id': 1, 'name': 'Fridge'}
        ]
        mock_api.return_value = mock_instance
        
        response = client.get('/api/locations')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
    
    @patch('app.routes.GrocyAPI')
    def test_get_categories(self, mock_api, client):
        """Test get categories endpoint"""
        mock_instance = Mock()
        mock_instance.get_product_groups.return_value = [
            {'id': 1, 'name': 'Dairy'}
        ]
        mock_api.return_value = mock_instance
        
        response = client.get('/api/categories')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
    
    def test_404_error(self, client):
        """Test 404 error handler"""
        response = client.get('/nonexistent')
        assert response.status_code == 404
        data = response.get_json()
        assert data['error'] == 'Not found'
