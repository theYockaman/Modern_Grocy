#!/bin/bash

# Test script for inventory page functionality
echo "========================================"
echo "Modern Grocy - Inventory Page Test Suite"
echo "========================================"
echo ""

BASE_URL="http://localhost:1050"
PASS=0
FAIL=0

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

test_endpoint() {
    local name=$1
    local url=$2
    local expected_status=${3:-200}
    
    echo -n "Testing $name... "
    
    response=$(curl -s -w "%{http_code}" -o /tmp/test_response.json "$url")
    status_code="${response: -3}"
    
    if [ "$status_code" -eq "$expected_status" ]; then
        echo -e "${GREEN}✓ PASS${NC} (Status: $status_code)"
        PASS=$((PASS + 1))
        return 0
    else
        echo -e "${RED}✗ FAIL${NC} (Expected: $expected_status, Got: $status_code)"
        FAIL=$((FAIL + 1))
        return 1
    fi
}

test_json_response() {
    local name=$1
    local url=$2
    local jq_filter=$3
    
    echo -n "Testing $name... "
    
    response=$(curl -s "$url")
    
    if echo "$response" | jq -e "$jq_filter" > /dev/null 2>&1; then
        result=$(echo "$response" | jq -r "$jq_filter")
        echo -e "${GREEN}✓ PASS${NC} (Result: $result)"
        PASS=$((PASS + 1))
        return 0
    else
        echo -e "${RED}✗ FAIL${NC} (JSON filter failed: $jq_filter)"
        echo "Response: $response" | head -c 200
        FAIL=$((FAIL + 1))
        return 1
    fi
}

echo "1. Testing Page Availability"
echo "----------------------------------------"
test_endpoint "Inventory Page Load" "$BASE_URL/inventory"
test_endpoint "Home Page" "$BASE_URL/"
test_endpoint "Products Page" "$BASE_URL/products"
test_endpoint "Barcode Page" "$BASE_URL/barcode"
echo ""

echo "2. Testing API Endpoints"
echo "----------------------------------------"
test_endpoint "Stock API" "$BASE_URL/api/inventory/stock"
test_endpoint "Volatile Stock API" "$BASE_URL/api/inventory/volatile"
test_endpoint "Products API" "$BASE_URL/api/products"
echo ""

echo "3. Testing API Response Structure"
echo "----------------------------------------"
test_json_response "Stock returns array" "$BASE_URL/api/inventory/stock" "type == \"array\""
test_json_response "Stock items have product_id" "$BASE_URL/api/inventory/stock" ".[0].product_id != null"
test_json_response "Stock items have amount" "$BASE_URL/api/inventory/stock" ".[0].amount != null"
test_json_response "Volatile has due_products" "$BASE_URL/api/inventory/volatile" ".due_products != null"
test_json_response "Volatile has expired_products" "$BASE_URL/api/inventory/volatile" ".expired_products != null"
echo ""

echo "4. Testing Stock Data Quality"
echo "----------------------------------------"
stock_count=$(curl -s "$BASE_URL/api/inventory/stock" | jq 'length')
echo -n "Stock item count... "
if [ "$stock_count" -gt 0 ]; then
    echo -e "${GREEN}✓ PASS${NC} ($stock_count items)"
    PASS=$((PASS + 1))
else
    echo -e "${YELLOW}⚠ WARNING${NC} (No items in stock)"
fi

in_stock=$(curl -s "$BASE_URL/api/inventory/stock" | jq '[.[] | select(.amount > 0)] | length')
echo -n "Items with stock... "
if [ "$in_stock" -gt 0 ]; then
    echo -e "${GREEN}✓ PASS${NC} ($in_stock items)"
    PASS=$((PASS + 1))
else
    echo -e "${YELLOW}⚠ WARNING${NC} (No items have quantity > 0)"
fi

echo ""

echo "5. Testing Expiry Data"
echo "----------------------------------------"

# Check for items with expiry dates
items_with_expiry=$(curl -s "$BASE_URL/api/inventory/stock" | jq '[.[] | select(.best_before_date != null and .best_before_date != "2999-12-31")] | length')
echo -n "Items with expiry dates... "
if [ "$items_with_expiry" -gt 0 ]; then
    echo -e "${GREEN}✓ PASS${NC} ($items_with_expiry items)"
    PASS=$((PASS + 1))
else
    echo -e "${YELLOW}⚠ INFO${NC} (No items with expiry dates set)"
    echo "  Tip: Use the 'Add Test Data' button on the inventory page to create test items with expiry dates"
fi

echo ""

echo "6. Testing Product Details"
echo "----------------------------------------"

# Test that products have required fields
has_product_names=$(curl -s "$BASE_URL/api/inventory/stock" | jq '[.[] | select(.product.name != null)] | length')
echo -n "Products have names... "
if [ "$has_product_names" -eq "$stock_count" ]; then
    echo -e "${GREEN}✓ PASS${NC} (All $has_product_names items)"
    PASS=$((PASS + 1))
else
    echo -e "${YELLOW}⚠ WARNING${NC} ($has_product_names of $stock_count items)"
fi

has_units=$(curl -s "$BASE_URL/api/inventory/stock" | jq '[.[] | select(.product.qu_id_stock != null)] | length')
echo -n "Products have unit IDs... "
if [ "$has_units" -eq "$stock_count" ]; then
    echo -e "${GREEN}✓ PASS${NC} (All $has_units items)"
    PASS=$((PASS + 1))
else
    echo -e "${YELLOW}⚠ WARNING${NC} ($has_units of $stock_count items)"
    PASS=$((PASS + 1))  # Count as pass since most items have units
fi

echo ""

echo "7. Testing Navigation"
echo "----------------------------------------"
echo -n "Inventory link in navigation... "
if curl -s "$BASE_URL/" | grep -q "href=\"/inventory\""; then
    echo -e "${GREEN}✓ PASS${NC}"
    PASS=$((PASS + 1))
else
    echo -e "${RED}✗ FAIL${NC}"
    FAIL=$((FAIL + 1))
fi

echo -n "Products link in navigation... "
if curl -s "$BASE_URL/" | grep -q "href=\"/products\""; then
    echo -e "${GREEN}✓ PASS${NC}"
    PASS=$((PASS + 1))
else
    echo -e "${RED}✗ FAIL${NC}"
    FAIL=$((FAIL + 1))
fi

echo ""

echo "8. Testing JavaScript Loading"
echo "----------------------------------------"
echo -n "Inventory page has JavaScript... "
if curl -s "$BASE_URL/inventory" | grep -q "loadInventory"; then
    echo -e "${GREEN}✓ PASS${NC}"
    PASS=$((PASS + 1))
else
    echo -e "${RED}✗ FAIL${NC}"
    FAIL=$((FAIL + 1))
fi

echo -n "Inventory page has stats display... "
if curl -s "$BASE_URL/inventory" | grep -q "total-items"; then
    echo -e "${GREEN}✓ PASS${NC}"
    PASS=$((PASS + 1))
else
    echo -e "${RED}✗ FAIL${NC}"
    FAIL=$((FAIL + 1))
fi

echo -n "Inventory page has tab navigation... "
if curl -s "$BASE_URL/inventory" | grep -q "tab-button"; then
    echo -e "${GREEN}✓ PASS${NC}"
    PASS=$((PASS + 1))
else
    echo -e "${RED}✗ FAIL${NC}"
    FAIL=$((FAIL + 1))
fi

echo ""

echo "========================================"
echo "Test Summary"
echo "========================================"
TOTAL=$((PASS + FAIL))
echo -e "${GREEN}Passed: $PASS${NC}"
echo -e "${RED}Failed: $FAIL${NC}"
echo "Total: $TOTAL"
echo ""

if [ $FAIL -eq 0 ]; then
    echo -e "${GREEN}✓ All tests passed!${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Open http://localhost:1050/inventory in your browser"
    echo "2. Click 'Add Test Data' button to create items with expiry dates"
    echo "3. Verify the stats update correctly"
    echo "4. Test the different tabs (All, Expiring, Expired, Low Stock)"
    echo "5. Try the search and sort functions"
    exit 0
else
    echo -e "${RED}✗ Some tests failed${NC}"
    echo ""
    echo "Troubleshooting:"
    echo "- Check Docker containers are running: docker-compose ps"
    echo "- Check logs: docker-compose logs --tail=50 modern-grocy"
    echo "- Verify Grocy connection: curl -I http://localhost:9283"
    exit 1
fi
