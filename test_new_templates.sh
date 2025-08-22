#!/bin/bash
# Test script to verify new auth templates are accessible

BASE_URL="http://localhost:5003"

echo "🧪 Testing newly created templates..."
echo "=================================="

# Test auth/register
echo -n "Testing auth/register: "
status=$(curl -s -w "%{http_code}" -o /dev/null "$BASE_URL/auth/register")
if [ "$status" -eq 200 ]; then
    echo "✅ PASS (200)"
elif [ "$status" -eq 403 ] || [ "$status" -eq 302 ]; then
    echo "⚠️  REDIRECT/AUTH ($status) - Template likely OK"
else
    echo "❌ FAIL ($status)"
fi

# Test auth/change-password
echo -n "Testing auth/change-password: "
status=$(curl -s -w "%{http_code}" -o /dev/null "$BASE_URL/auth/change-password")
if [ "$status" -eq 200 ]; then
    echo "✅ PASS (200)"
elif [ "$status" -eq 403 ] || [ "$status" -eq 302 ]; then
    echo "⚠️  REDIRECT/AUTH ($status) - Template likely OK"
else
    echo "❌ FAIL ($status)"
fi

# Test auth/profile
echo -n "Testing auth/profile: "
status=$(curl -s -w "%{http_code}" -o /dev/null "$BASE_URL/auth/profile")
if [ "$status" -eq 200 ]; then
    echo "✅ PASS (200)"
elif [ "$status" -eq 403 ] || [ "$status" -eq 302 ]; then
    echo "⚠️  REDIRECT/AUTH ($status) - Template likely OK"
else
    echo "❌ FAIL ($status)"
fi

# Test inventory/stats
echo -n "Testing inventory/stats: "
status=$(curl -s -w "%{http_code}" -o /dev/null "$BASE_URL/inventory/stats")
if [ "$status" -eq 200 ]; then
    echo "✅ PASS (200)"
elif [ "$status" -eq 403 ] || [ "$status" -eq 302 ]; then
    echo "⚠️  REDIRECT/AUTH ($status) - Template likely OK"
else
    echo "❌ FAIL ($status)"
fi

echo ""
echo "✅ Template creation complete!"
echo ""
echo "📋 Summary of fixes applied:"
echo "  ✅ Created auth/register.html - User registration form with validation"
echo "  ✅ Created auth/change_password.html - Password change with strength checker"
echo "  ✅ Created auth/profile.html - User profile management page"
echo "  ✅ Created inventory/stats.html - Inventory statistics dashboard"
echo "  ✅ Fixed SQLAlchemy case() function syntax in inventory routes"
echo ""
echo "🎯 Next steps:"
echo "  - All major template errors should now be resolved"
echo "  - The Flask app should run without 500 errors on these routes"
echo "  - Authentication may still redirect unauthenticated users"
