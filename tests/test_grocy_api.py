"""
Tests for Grocy API Wrapper
"""
import pytest
from unittest.mock import Mock, patch
from app.grocy_api import GrocyAPI, GrocyAPIException


@pytest.fixture
def api():
    """Create GrocyAPI instance for testing"""
    return GrocyAPI('http://test-grocy.com', 'test-api-key')


@pytest.fixture
def mock_response():
    """Create mock response object"""
    mock = Mock()
    mock.status_code = 200
    mock.json.return_value = {'id': 1, 'name': 'Test Product'}
    mock.content = b'{"id": 1}'
    return mock


class TestGrocyAPI:
    """Test GrocyAPI class"""
    
    def test_init(self, api):
        """Test API initialization"""
        assert api.base_url == 'http://test-grocy.com'
        assert api.api_key == 'test-api-key'
        assert 'GROCY-API-KEY' in api.session.headers
        assert api.session.headers['GROCY-API-KEY'] == 'test-api-key'
    
    @patch('requests.Session.request')
    def test_make_request_success(self, mock_request, api, mock_response):
        """Test successful API request"""
        mock_request.return_value = mock_response
        
        result = api._make_request('GET', '/test')
        
        assert result == {'id': 1, 'name': 'Test Product'}
        mock_request.assert_called_once()
    
    @patch('requests.Session.request')
    def test_make_request_no_content(self, mock_request, api):
        """Test API request with no content response"""
        mock_resp = Mock()
        mock_resp.status_code = 204
        mock_resp.content = b''
        mock_request.return_value = mock_resp
        
        result = api._make_request('DELETE', '/test')
        
        assert result == {}
    
    @patch('requests.Session.request')
    def test_make_request_failure(self, mock_request, api):
        """Test failed API request"""
        mock_resp = Mock()
        mock_resp.status_code = 404
        mock_resp.raise_for_status.side_effect = Exception('Not found')
        mock_resp.json.return_value = {'error': 'Not found'}
        mock_request.return_value = mock_resp
        
        with pytest.raises(GrocyAPIException):
            api._make_request('GET', '/test')
    
    @patch.object(GrocyAPI, '_make_request')
    def test_get_products(self, mock_request, api):
        """Test get products"""
        mock_request.return_value = [{'id': 1, 'name': 'Product 1'}]
        
        result = api.get_products()
        
        assert len(result) == 1
        assert result[0]['name'] == 'Product 1'
        mock_request.assert_called_once_with('GET', '/objects/products')
    
    @patch.object(GrocyAPI, '_make_request')
    def test_get_product(self, mock_request, api):
        """Test get single product"""
        mock_request.return_value = {'id': 1, 'name': 'Product 1'}
        
        result = api.get_product(1)
        
        assert result['id'] == 1
        mock_request.assert_called_once_with('GET', '/objects/products/1')
    
    @patch.object(GrocyAPI, '_make_request')
    def test_create_product(self, mock_request, api):
        """Test create product"""
        product_data = {'name': 'New Product'}
        mock_request.return_value = {'id': 2, **product_data}
        
        result = api.create_product(product_data)
        
        assert result['name'] == 'New Product'
        mock_request.assert_called_once()
    
    @patch.object(GrocyAPI, '_make_request')
    def test_add_stock(self, mock_request, api):
        """Test add stock"""
        mock_request.return_value = {'success': True}
        
        result = api.add_stock(1, 5, '2024-12-31', 10.99, 1)
        
        assert result['success'] is True
        args = mock_request.call_args
        assert args[0][0] == 'POST'
        assert '/stock/products/1/add' in args[0][1]
    
    @patch.object(GrocyAPI, '_make_request')
    def test_consume_stock(self, mock_request, api):
        """Test consume stock"""
        mock_request.return_value = {'success': True}
        
        result = api.consume_stock(1, 2, False)
        
        assert result['success'] is True
        mock_request.assert_called_once()
    
    @patch.object(GrocyAPI, '_make_request')
    def test_get_product_by_barcode(self, mock_request, api):
        """Test barcode lookup"""
        mock_request.return_value = {'id': 1, 'name': 'Product 1'}
        
        result = api.get_product_by_barcode('123456789')
        
        assert result['id'] == 1
        mock_request.assert_called_once_with('GET', '/stock/products/by-barcode/123456789')
    
    @patch.object(GrocyAPI, '_make_request')
    def test_get_shopping_list(self, mock_request, api):
        """Test get shopping list"""
        mock_request.return_value = [{'id': 1, 'product_id': 1}]
        
        result = api.get_shopping_list()
        
        assert len(result) == 1
        mock_request.assert_called_once_with('GET', '/objects/shopping_list')
    
    @patch.object(GrocyAPI, '_make_request')
    def test_add_to_shopping_list(self, mock_request, api):
        """Test add to shopping list"""
        mock_request.return_value = {'success': True}
        
        result = api.add_to_shopping_list(1, 2, 'Test note')
        
        assert result['success'] is True
        mock_request.assert_called_once()
    
    @patch.object(GrocyAPI, '_make_request')
    def test_health_check_success(self, mock_request, api):
        """Test successful health check"""
        mock_request.return_value = {'grocy_version': '3.0.0'}
        
        result = api.health_check()
        
        assert result is True
    
    @patch.object(GrocyAPI, '_make_request')
    def test_health_check_failure(self, mock_request, api):
        """Test failed health check"""
        mock_request.side_effect = GrocyAPIException('Connection failed')
        
        result = api.health_check()
        
        assert result is False
