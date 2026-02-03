#!/bin/bash
# Test script for new product search and inventory link features

BASE_URL="http://localhost:1050"
COOKIE_FILE="/tmp/test_cookies.txt"

echo "=========================================="
echo "Product Search & Inventory Link Tests"
echo "=========================================="
echo ""

# Test counter
PASSED=0
FAILED=0

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

# Clean up
rm -f "$COOKIE_FILE"

# Login first
echo "Logging in..."
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL/api/auth/login" \
    -H "Content-Type: application/json" \
    -d '{"user_id": 1, "location_id": 2, "remember": false}' \
    -c "$COOKIE_FILE")

if echo "$LOGIN_RESPONSE" | jq -e '.success' > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC} Login successful"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Login failed"
    ((FAILED++))
    exit 1
fi

echo ""
echo "Testing inventory page features..."

# Check if inventory page has clickable product links
INVENTORY_HTML=$(curl -s "$BASE_URL/inventory" -b "$COOKIE_FILE")

if echo "$INVENTORY_HTML" | grep -q "openProductFromInventory"; then
    echo -e "${GREEN}✓${NC} Inventory page has openProductFromInventory function"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} openProductFromInventory function not found"
    ((FAILED++))
fi

if echo "$INVENTORY_HTML" | grep -q 'href="/products".*onclick.*openProductFromInventory'; then
    echo -e "${GREEN}✓${NC} Product names are clickable links"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Product names are not clickable"
    ((FAILED++))
fi

echo ""
echo "Testing products page features..."

# Check if products page has async filterProducts
PRODUCTS_HTML=$(curl -s "$BASE_URL/products" -b "$COOKIE_FILE")

if echo "$PRODUCTS_HTML" | grep -q "async function filterProducts"; then
    echo -e "${GREEN}✓${NC} filterProducts is now async (supports barcode search)"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} filterProducts is not async"
    ((FAILED++))
fi

if echo "$PRODUCTS_HTML" | grep -q "barcode.toLowerCase().includes(searchTerm)"; then
    echo -e "${GREEN}✓${NC} Barcode search logic present"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Barcode search logic not found"
    ((FAILED++))
fi

if echo "$PRODUCTS_HTML" | grep -q "Try a different search term or barcode"; then
    echo -e "${GREEN}✓${NC} Updated search message includes barcode"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Search message not updated"
    ((FAILED++))
fi

# Test URL parameter handling for product edit
if echo "$PRODUCTS_HTML" | grep -q "urlParams.get('edit')"; then
    echo -e "${GREEN}✓${NC} Products page handles edit URL parameter"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Edit URL parameter handling not found"
    ((FAILED++))
fi

echo ""
echo "Testing integration..."

# Test accessing products page with edit parameter
EDIT_URL_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" "$BASE_URL/products?edit=1" -b "$COOKIE_FILE")
if [ "$EDIT_URL_RESPONSE" = "200" ]; then
    echo -e "${GREEN}✓${NC} Products page accessible with edit parameter"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Products page with edit parameter failed (HTTP $EDIT_URL_RESPONSE)"
    ((FAILED++))
fi

echo ""
echo "=========================================="
echo "Test Results"
echo "=========================================="
echo -e "Passed: ${GREEN}$PASSED${NC}"
echo -e "Failed: ${RED}$FAILED${NC}"
echo "Total: $((PASSED + FAILED))"

if [ $FAILED -eq 0 ]; then
    echo -e "\n${GREEN}All tests passed!${NC}"
    exit 0
else
    echo -e "\n${RED}Some tests failed!${NC}"
    exit 1
fi
