# Modern Grocy API Documentation

This document describes the REST API endpoints provided by Modern Grocy.

## Base URL

```
http://localhost:1050
```

## Authentication

Modern Grocy uses the Grocy API which requires an API key. Configure this in your `.env` file:

```bash
GROCY_API_KEY=your-api-key-here
```

## Health Check

### GET /health

Check the health status of Modern Grocy and its connection to Grocy.

**Response:**
```json
{
  "status": "healthy",
  "grocy_connected": true
}
```

**Status Codes:**
- `200 OK` - Service is healthy
- `503 Service Unavailable` - Service is degraded or unhealthy

---

## Products

### GET /api/products

Get all products from Grocy.

**Response:**
```json
[
  {
    "id": 1,
    "name": "Milk",
    "description": "Fresh milk",
    "barcode": "123456789",
    "product_group_id": 1
  }
]
```

### GET /api/products/:id

Get a specific product by ID.

**Parameters:**
- `id` (integer) - Product ID

**Response:**
```json
{
  "id": 1,
  "name": "Milk",
  "description": "Fresh milk",
  "barcode": "123456789"
}
```

**Status Codes:**
- `200 OK` - Product found
- `404 Not Found` - Product does not exist

### POST /api/products

Create a new product.

**Request Body:**
```json
{
  "name": "New Product",
  "description": "Product description",
  "barcode": "987654321",
  "product_group_id": 1
}
```

**Response:**
```json
{
  "id": 2,
  "name": "New Product",
  "description": "Product description",
  "barcode": "987654321"
}
```

**Status Codes:**
- `201 Created` - Product created successfully
- `400 Bad Request` - Invalid request data

---

## Stock

### GET /api/stock

Get all stock items.

**Response:**
```json
[
  {
    "product_id": 1,
    "product": {
      "id": 1,
      "name": "Milk"
    },
    "amount": 5,
    "best_before_date": "2024-12-31",
    "location_id": 1
  }
]
```

### POST /api/stock/:product_id/add

Add stock for a product.

**Parameters:**
- `product_id` (integer) - Product ID

**Request Body:**
```json
{
  "amount": 2,
  "best_before_date": "2024-12-31",
  "price": 3.99,
  "location_id": 1
}
```

**Required Fields:**
- `amount` (number) - Amount to add

**Optional Fields:**
- `best_before_date` (string) - Best before date (YYYY-MM-DD)
- `price` (number) - Purchase price
- `location_id` (integer) - Storage location ID

**Response:**
```json
{
  "id": 123,
  "transaction_id": "abc-123",
  "amount": 2
}
```

**Status Codes:**
- `200 OK` - Stock added successfully
- `400 Bad Request` - Invalid request data
- `404 Not Found` - Product not found

### POST /api/stock/:product_id/consume

Consume/remove stock for a product.

**Parameters:**
- `product_id` (integer) - Product ID

**Request Body:**
```json
{
  "amount": 1,
  "spoiled": false
}
```

**Required Fields:**
- `amount` (number) - Amount to consume

**Optional Fields:**
- `spoiled` (boolean) - Whether product was spoiled (default: false)

**Response:**
```json
{
  "id": 124,
  "transaction_id": "def-456",
  "amount": 1
}
```

**Status Codes:**
- `200 OK` - Stock consumed successfully
- `400 Bad Request` - Invalid request data
- `404 Not Found` - Product not found or insufficient stock

---

## Barcode

### GET /api/barcode/:barcode

Look up a product by barcode.

**Parameters:**
- `barcode` (string) - Product barcode

**Response:**
```json
{
  "product": {
    "id": 1,
    "name": "Milk",
    "barcode": "123456789"
  },
  "stock_amount": 5
}
```

**Status Codes:**
- `200 OK` - Product found
- `404 Not Found` - Barcode not recognized

**Example:**
```bash
curl http://localhost:1050/api/barcode/123456789
```

---

## Shopping List

### GET /api/shopping-list

Get all items on the shopping list.

**Response:**
```json
[
  {
    "id": 1,
    "product_id": 1,
    "product": {
      "name": "Milk"
    },
    "amount": 2,
    "note": "Organic preferred"
  }
]
```

### POST /api/shopping-list/add

Add an item to the shopping list.

**Request Body:**
```json
{
  "product_id": 1,
  "amount": 2,
  "note": "Organic preferred"
}
```

**Required Fields:**
- `product_id` (integer) - Product ID

**Optional Fields:**
- `amount` (number) - Amount needed (default: 1)
- `note` (string) - Additional notes

**Response:**
```json
{
  "id": 1,
  "product_id": 1,
  "amount": 2
}
```

**Status Codes:**
- `201 Created` - Item added to shopping list
- `400 Bad Request` - Invalid request data

---

## Locations

### GET /api/locations

Get all storage locations.

**Response:**
```json
[
  {
    "id": 1,
    "name": "Refrigerator",
    "description": "Main fridge"
  },
  {
    "id": 2,
    "name": "Pantry",
    "description": "Dry goods storage"
  }
]
```

---

## Categories

### GET /api/categories

Get all product categories/groups.

**Response:**
```json
[
  {
    "id": 1,
    "name": "Dairy",
    "description": "Dairy products"
  },
  {
    "id": 2,
    "name": "Vegetables",
    "description": "Fresh vegetables"
  }
]
```

---

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "error": "Error message description"
}
```

### Common Error Status Codes

- `400 Bad Request` - Invalid request data
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error
- `503 Service Unavailable` - Service temporarily unavailable

---

## Rate Limiting

Currently, there is no rate limiting implemented. For production use, consider adding rate limiting middleware.

---

## CORS

CORS is not configured by default. If you need to access the API from a different origin, you'll need to configure CORS in the Flask application.

Add to `app/__init__.py`:
```python
from flask_cors import CORS

def create_app():
    app = Flask(__name__)
    CORS(app)  # Enable CORS for all routes
    # ... rest of configuration
```

---

## Examples

### Adding Stock via cURL

```bash
curl -X POST http://localhost:1050/api/stock/1/add \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 3,
    "best_before_date": "2024-12-31",
    "price": 2.99
  }'
```

### Getting Products via JavaScript

```javascript
async function getProducts() {
  const response = await fetch('http://localhost:1050/api/products');
  const products = await response.json();
  console.log(products);
}
```

### Adding to Shopping List via Python

```python
import requests

url = 'http://localhost:1050/api/shopping-list/add'
data = {
    'product_id': 1,
    'amount': 2,
    'note': 'Organic preferred'
}

response = requests.post(url, json=data)
print(response.json())
```

---

## Webhook Support (Future)

Webhook support is planned for future releases. This will allow Modern Grocy to notify external systems of events such as:
- Low stock alerts
- Items added/removed
- Shopping list changes

---

## API Versioning

Currently, the API is unversioned. Future versions may introduce versioning:
```
/api/v1/products
/api/v2/products
```

---

## Testing the API

You can test the API using:

1. **Browser** - For GET requests
2. **cURL** - For all request types
3. **Postman** - For interactive testing
4. **Python/JavaScript** - For programmatic access

### Postman Collection

You can create a Postman collection with these endpoints for easy testing.

---

## Support

For API issues or questions:
1. Check the logs: `docker-compose logs modern-grocy`
2. Verify Grocy connection: `curl http://localhost:1050/health`
3. Check Grocy API documentation: https://grocy.info/api
4. If you see 401 errors, make sure you've configured the GROCY_API_KEY in .env
5. Open a GitHub issue

---

## Related Resources

- [Grocy API Documentation](https://grocy.info/api)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [REST API Best Practices](https://restfulapi.net/)
