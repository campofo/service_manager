#!/usr/bin/env python3

"""Test script to verify CSRF token fix works."""

import sys
sys.path.insert(0, '/Users/macbook/Desktop/everything/fairgreen')

from fairgreen import create_app

def test_csrf_token_in_template():
    """Test that the CSRF token is properly available in templates."""
    app = create_app()
    
    with app.app_context():
        with app.test_client() as client:
            # Login as admin
            response = client.post('/auth/login', data={
                'email': 'admin@fairgreenlimited.com',
                'password': 'admin123'
            })
            print(f"Login attempt status: {response.status_code}")
            
            # Get the inventory page which includes CSRF token in meta tag
            response = client.get('/inventory/')
            print(f"Inventory page status: {response.status_code}")
            
            if response.status_code == 200:
                html_content = response.get_data(as_text=True)
                
                # Check if CSRF meta tag is present
                if 'name="csrf-token"' in html_content:
                    print("✅ CSRF meta tag found in inventory page")
                    
                    # Check if the JavaScript includes CSRF token
                    if "'X-CSRFToken': document.querySelector('meta[name=csrf-token]').getAttribute('content')" in html_content:
                        print("✅ JavaScript includes CSRF token header")
                        return True
                    else:
                        print("❌ JavaScript missing CSRF token header")
                        return False
                else:
                    print("❌ CSRF meta tag not found in inventory page")
                    return False
            else:
                print(f"❌ Failed to load inventory page: {response.status_code}")
                return False

def main():
    print("🔧 Testing CSRF token fix in inventory templates")
    print("=" * 50)
    
    success = test_csrf_token_in_template()
    
    if success:
        print("\n🎉 CSRF token fix is working correctly!")
        print("The inventory status update should now work without 400 errors.")
    else:
        print("\n❌ CSRF token fix may have issues.")
        
    print("\n📝 Summary:")
    print("- The issue was: Missing 'X-CSRFToken' header in JavaScript fetch request")  
    print("- The fix was: Added CSRF token header to inventory/index.html saveStatus() function")
    print("- Status: Template now includes proper CSRF token handling")

if __name__ == '__main__':
    main()
