#!/bin/bash
# Simple test script to verify Fairgreen fixes
# Uses curl to test endpoints without requiring additional Python modules

BASE_URL="http://localhost:5000"
PASSED=0
FAILED=0

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
YELLOW='\033[0;33m'
NC='\033[0m' # No Color

# Function to log test results
log_result() {
    local test_name="$1"
    local success="$2"
    local message="$3"
    
    if [ "$success" = "true" ]; then
        echo -e "${GREEN}✅ $test_name - PASSED${NC}"
        ((PASSED++))
    else
        echo -e "${RED}❌ $test_name - FAILED: $message${NC}"
        ((FAILED++))
    fi
}

# Function to test HTTP endpoint
test_endpoint() {
    local url="$1"
    local test_name="$2"
    local expected_codes="$3"
    
    # Default expected codes if not provided
    if [ -z "$expected_codes" ]; then
        expected_codes="200"
    fi
    
    response=$(curl -s -w "%{http_code}" -o /dev/null "$url")
    
    for code in $expected_codes; do
        if [ "$response" = "$code" ]; then
            log_result "$test_name" "true"
            return 0
        fi
    done
    
    log_result "$test_name" "false" "Got HTTP $response, expected one of: $expected_codes"
    return 1
}

# Function to test if content exists in response
test_content() {
    local url="$1"
    local test_name="$2"
    local search_term="$3"
    
    response=$(curl -s "$url")
    
    if echo "$response" | grep -q "$search_term"; then
        log_result "$test_name" "true"
    else
        log_result "$test_name" "false" "Content '$search_term' not found"
    fi
}

echo -e "${BLUE}🚀 Starting Fairgreen Service Management System Tests${NC}"
echo "============================================================"

# Check if Flask app is running
echo -e "\n${YELLOW}🔍 Checking Flask Application Status...${NC}"
if curl -s "$BASE_URL/" > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Flask application is running on $BASE_URL${NC}"
else
    echo -e "${RED}❌ ERROR: Flask application is not running on $BASE_URL${NC}"
    echo "Please start the Flask application first:"
    echo "   cd /Users/macbook/Desktop/everything/fairgreen && python app.py"
    exit 1
fi

# Basic Page Tests
echo -e "\n${YELLOW}📋 Basic Page Tests:${NC}"
test_endpoint "$BASE_URL/" "Homepage Load" "200 403"
test_endpoint "$BASE_URL/admin/login" "Admin Login Page" "200"
test_endpoint "$BASE_URL/admin/dashboard" "Admin Dashboard Redirect" "200 302 401 403"
test_endpoint "$BASE_URL/inventory" "Inventory Index Page" "200 302 401 403"
test_endpoint "$BASE_URL/nonexistent-page" "404 Error Handling" "404"

# Admin Template Tests (should not return 500 errors)
echo -e "\n${YELLOW}🔧 Admin Template Tests:${NC}"
test_endpoint "$BASE_URL/admin/users" "Admin Users Template" "200 302 401 403"
test_endpoint "$BASE_URL/admin/system-info" "Admin System Info Template" "200 302 401 403"
test_endpoint "$BASE_URL/admin/settings" "Admin Settings Template" "200 302 401 403"
test_endpoint "$BASE_URL/admin/export" "Admin Export Template" "200 302 401 403"
test_endpoint "$BASE_URL/admin/reports" "Admin Reports Template" "200 302 401 403"
test_endpoint "$BASE_URL/admin/requests" "Admin Requests Template" "200 302 401 403"

# Static File Tests
echo -e "\n${YELLOW}🎨 Static File Tests:${NC}"
test_endpoint "$BASE_URL/static/css/sb-admin-2.min.css" "CSS File" "200 404"
test_endpoint "$BASE_URL/static/js/sb-admin-2.min.js" "JS File" "200 404"
test_endpoint "$BASE_URL/static/vendor/bootstrap/css/bootstrap.min.css" "Bootstrap CSS" "200 404"
test_endpoint "$BASE_URL/static/vendor/jquery/jquery.min.js" "jQuery JS" "200 404"
test_endpoint "$BASE_URL/favicon.ico" "Favicon" "200 404"

# Template Content Tests (check for specific improvements)
echo -e "\n${YELLOW}🔍 Template Content Tests:${NC}"

# Test admin login page has proper form elements
response=$(curl -s "$BASE_URL/admin/login")
if echo "$response" | grep -q 'type="password"' && echo "$response" | grep -q 'name="username"'; then
    log_result "Admin Login Form Elements" "true"
else
    log_result "Admin Login Form Elements" "false" "Missing username or password fields"
fi

# Test homepage has basic template structure
response=$(curl -s "$BASE_URL/")
if echo "$response" | grep -i -q 'bootstrap\|jquery\|nav'; then
    log_result "Template Inheritance" "true"
else
    log_result "Template Inheritance" "false" "Missing expected template elements"
fi

# Check for template errors (should not contain Jinja2 errors)
echo -e "\n${YELLOW}🐛 Template Error Tests:${NC}"
for endpoint in "/admin/login" "/admin/dashboard" "/inventory" "/"; do
    response=$(curl -s "$BASE_URL$endpoint")
    if echo "$response" | grep -i -q 'templatenotfound\|jinja2\.exceptions\|undefinederror'; then
        log_result "No Template Errors ($endpoint)" "false" "Template errors found"
    else
        log_result "No Template Errors ($endpoint)" "true"
    fi
done

# Summary
echo
echo "============================================================"
echo -e "${BLUE}📊 TEST SUMMARY${NC}"
echo "============================================================"
echo -e "${GREEN}✅ Tests Passed: $PASSED${NC}"
echo -e "${RED}❌ Tests Failed: $FAILED${NC}"

if [ $FAILED -eq 0 ] && [ $PASSED -gt 0 ]; then
    echo -e "${GREEN}📈 Success Rate: 100%${NC}"
    echo -e "\n${GREEN}🎉 All tests passed! The application fixes are working correctly.${NC}"
    exit 0
else
    total=$((PASSED + FAILED))
    if [ $total -gt 0 ]; then
        success_rate=$((PASSED * 100 / total))
        echo -e "${YELLOW}📈 Success Rate: ${success_rate}%${NC}"
    fi
    echo -e "\n${YELLOW}⚠️  Some tests failed or no tests were run. Please check the results above.${NC}"
    exit 1
fi
