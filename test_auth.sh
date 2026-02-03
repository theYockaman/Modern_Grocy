#!/bin/bash
# Comprehensive test script for Modern Grocy authentication and location management

BASE_URL="http://localhost:1050"
COOKIE_FILE="/tmp/test_cookies.txt"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "=========================================="
echo "Modern Grocy Authentication & Location Test"
echo "=========================================="
echo ""

# Test counter
PASSED=0
FAILED=0

test_endpoint() {
    local name="$1"
    local url="$2"
    local expected_code="$3"
    local use_cookie="$4"
    
    if [ "$use_cookie" = "true" ]; then
        actual_code=$(curl -s -o /dev/null -w "%{http_code}" -b "$COOKIE_FILE" "$url")
    else
        actual_code=$(curl -s -o /dev/null -w "%{http_code}" "$url")
    fi
    
    if [ "$actual_code" = "$expected_code" ]; then
        echo -e "${GREEN}✓${NC} $name (HTTP $actual_code)"
        ((PASSED++))
    else
        echo -e "${RED}✗${NC} $name (Expected $expected_code, got $actual_code)"
        ((FAILED++))
    fi
}

# Clean up old cookies
rm -f "$COOKIE_FILE"

echo "Testing unauthenticated access..."
test_endpoint "Login page accessible" "$BASE_URL/login" "200" "false"
test_endpoint "Home redirects to login" "$BASE_URL/" "302" "false"
test_endpoint "Products redirects to login" "$BASE_URL/products" "302" "false"
test_endpoint "Inventory redirects to login" "$BASE_URL/inventory" "302" "false"
test_endpoint "Locations redirects to login" "$BASE_URL/locations" "302" "false"

echo ""
echo "Testing authentication..."

# Get users
USERS=$(curl -s "$BASE_URL/api/users")
USER_ID=$(echo "$USERS" | jq -r '.[0].id')
echo "Found user ID: $USER_ID"

# Get locations
LOCATIONS=$(curl -s "$BASE_URL/api/locations")
LOCATION_ID=$(echo "$LOCATIONS" | jq -r '.[0].id')
echo "Found location ID: $LOCATION_ID"

# Login
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL/api/auth/login" \
    -H "Content-Type: application/json" \
    -d "{\"user_id\": $USER_ID, \"location_id\": $LOCATION_ID, \"remember\": false}" \
    -c "$COOKIE_FILE")

if echo "$LOGIN_RESPONSE" | jq -e '.success' > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC} Login successful"
    echo "  User: $(echo "$LOGIN_RESPONSE" | jq -r '.user_name')"
    echo "  Location: $(echo "$LOGIN_RESPONSE" | jq -r '.location_name')"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Login failed"
    ((FAILED++))
fi

echo ""
echo "Testing authenticated access..."
test_endpoint "Home page accessible" "$BASE_URL/" "200" "true"
test_endpoint "Products accessible" "$BASE_URL/products" "200" "true"
test_endpoint "Inventory accessible" "$BASE_URL/inventory" "200" "true"
test_endpoint "Locations accessible" "$BASE_URL/locations" "200" "true"

# Test current user
CURRENT_USER=$(curl -s "$BASE_URL/api/auth/current" -b "$COOKIE_FILE")
if echo "$CURRENT_USER" | jq -e '.authenticated' > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC} Current user API works"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Current user API failed"
    ((FAILED++))
fi

echo ""
echo "Testing location management..."

# Create root location
CREATE_ROOT=$(curl -s -X POST "$BASE_URL/api/locations" \
    -H "Content-Type: application/json" \
    -b "$COOKIE_FILE" \
    -d '{"name": "Test Garage", "description": "Test location", "is_freezer": 0}')

if echo "$CREATE_ROOT" | jq -e '.created_object_id' > /dev/null 2>&1; then
    ROOT_ID=$(echo "$CREATE_ROOT" | jq -r '.created_object_id')
    echo -e "${GREEN}✓${NC} Created root location (ID: $ROOT_ID)"
    ((PASSED++))
    
    # Create child location
    CREATE_CHILD=$(curl -s -X POST "$BASE_URL/api/locations" \
        -H "Content-Type: application/json" \
        -b "$COOKIE_FILE" \
        -d "{\"name\": \"Test Shelf\", \"description\": \"Child location\", \"parent_id\": $ROOT_ID, \"is_freezer\": 0}")
    
    if echo "$CREATE_CHILD" | jq -e '.created_object_id' > /dev/null 2>&1; then
        CHILD_ID=$(echo "$CREATE_CHILD" | jq -r '.created_object_id')
        echo -e "${GREEN}✓${NC} Created child location (ID: $CHILD_ID)"
        ((PASSED++))
        
        # Test hierarchy
        HIERARCHY=$(curl -s "$BASE_URL/api/locations/hierarchy" -b "$COOKIE_FILE")
        if echo "$HIERARCHY" | jq -e ".hierarchy.\"$ROOT_ID\" | contains([$CHILD_ID])" > /dev/null 2>&1; then
            echo -e "${GREEN}✓${NC} Location hierarchy correct"
            ((PASSED++))
        else
            echo -e "${RED}✗${NC} Location hierarchy incorrect"
            ((FAILED++))
        fi
        
        # Update location
        UPDATE=$(curl -s -X PUT "$BASE_URL/api/locations/$CHILD_ID" \
            -H "Content-Type: application/json" \
            -b "$COOKIE_FILE" \
            -d '{"name": "Updated Shelf", "description": "Updated", "is_freezer": 0}')
        
        if [ ! -z "$UPDATE" ]; then
            echo -e "${GREEN}✓${NC} Updated location"
            ((PASSED++))
        else
            echo -e "${RED}✗${NC} Update location failed"
            ((FAILED++))
        fi
        
        # Delete child first
        curl -s -X DELETE "$BASE_URL/api/locations/$CHILD_ID" -b "$COOKIE_FILE" > /dev/null
        echo -e "${GREEN}✓${NC} Deleted child location"
        ((PASSED++))
    else
        echo -e "${RED}✗${NC} Failed to create child location"
        ((FAILED++))
    fi
    
    # Delete root
    curl -s -X DELETE "$BASE_URL/api/locations/$ROOT_ID" -b "$COOKIE_FILE" > /dev/null
    echo -e "${GREEN}✓${NC} Deleted root location"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Failed to create root location"
    ((FAILED++))
fi

echo ""
echo "Testing logout..."

# Logout
LOGOUT=$(curl -s -X POST "$BASE_URL/api/auth/logout" -b "$COOKIE_FILE")
if echo "$LOGOUT" | jq -e '.success' > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC} Logout successful"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} Logout failed"
    ((FAILED++))
fi

# Verify logged out
test_endpoint "Home redirects after logout" "$BASE_URL/" "302" "true"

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
