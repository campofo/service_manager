#!/usr/bin/env python3
"""
Comprehensive Test Script for Fairgreen Service Management System
Tests all the fixes made to admin and inventory functionality.
"""

import sys
import os
import requests
import json
from datetime import datetime

# Add the fairgreen directory to the path
sys.path.insert(0, '/Users/macbook/Desktop/everything/fairgreen')

# Base URL for testing
BASE_URL = "http://localhost:5000"

class FairgreenTester:
    def __init__(self):
        self.session = requests.Session()
        self.test_results = {
            'passed': 0,
            'failed': 0,
            'errors': []
        }
        
    def log_result(self, test_name, success, message=""):
        """Log test results"""
        if success:
            print(f"✅ {test_name} - PASSED")
            self.test_results['passed'] += 1
        else:
            print(f"❌ {test_name} - FAILED: {message}")
            self.test_results['failed'] += 1
            self.test_results['errors'].append(f"{test_name}: {message}")

    def test_homepage(self):
        """Test homepage loads correctly"""
        try:
            response = self.session.get(f"{BASE_URL}/")
            self.log_result("Homepage Load", response.status_code == 200)
        except Exception as e:
            self.log_result("Homepage Load", False, str(e))

    def test_admin_login_page(self):
        """Test admin login page loads"""
        try:
            response = self.session.get(f"{BASE_URL}/admin/login")
            self.log_result("Admin Login Page", response.status_code == 200)
            
            # Check if the page contains expected elements
            if response.status_code == 200:
                content = response.text
                has_login_form = 'type="password"' in content and 'name="username"' in content
                self.log_result("Admin Login Form Elements", has_login_form)
        except Exception as e:
            self.log_result("Admin Login Page", False, str(e))

    def test_admin_dashboard_redirect(self):
        """Test admin dashboard redirects to login when not authenticated"""
        try:
            response = self.session.get(f"{BASE_URL}/admin/dashboard", allow_redirects=False)
            # Should redirect (302) or show unauthorized (401/403)
            success = response.status_code in [302, 401, 403]
            self.log_result("Admin Dashboard Redirect", success)
        except Exception as e:
            self.log_result("Admin Dashboard Redirect", False, str(e))

    def test_admin_templates(self):
        """Test admin template fixes"""
        admin_routes = [
            "/admin/users",
            "/admin/system-info", 
            "/admin/settings",
            "/admin/export",
            "/admin/reports"
        ]
        
        for route in admin_routes:
            try:
                response = self.session.get(f"{BASE_URL}{route}", allow_redirects=False)
                # Should redirect to login (302) or show unauthorized (401/403), not template error (500)
                success = response.status_code in [302, 401, 403]
                route_name = route.replace("/admin/", "Admin ").replace("-", " ").title()
                self.log_result(f"{route_name} Template", success)
            except Exception as e:
                self.log_result(f"{route_name} Template", False, str(e))

    def test_inventory_pages(self):
        """Test inventory page access"""
        try:
            response = self.session.get(f"{BASE_URL}/inventory", allow_redirects=False)
            success = response.status_code in [200, 302, 401, 403]
            self.log_result("Inventory Index Page", success)
        except Exception as e:
            self.log_result("Inventory Index Page", False, str(e))

    def test_404_handling(self):
        """Test 404 error handling"""
        try:
            response = self.session.get(f"{BASE_URL}/nonexistent-page")
            self.log_result("404 Error Handling", response.status_code == 404)
        except Exception as e:
            self.log_result("404 Error Handling", False, str(e))

    def test_static_files(self):
        """Test static file access"""
        static_files = [
            "/static/css/sb-admin-2.min.css",
            "/static/js/sb-admin-2.min.js",
            "/static/vendor/bootstrap/css/bootstrap.min.css",
            "/static/vendor/jquery/jquery.min.js"
        ]
        
        for static_file in static_files:
            try:
                response = self.session.get(f"{BASE_URL}{static_file}")
                success = response.status_code == 200
                file_name = static_file.split("/")[-1]
                self.log_result(f"Static File: {file_name}", success)
            except Exception as e:
                file_name = static_file.split("/")[-1]
                self.log_result(f"Static File: {file_name}", False, str(e))

    def test_favicon(self):
        """Test favicon access"""
        try:
            response = self.session.get(f"{BASE_URL}/favicon.ico")
            success = response.status_code == 200
            self.log_result("Favicon", success)
        except Exception as e:
            self.log_result("Favicon", False, str(e))

    def attempt_admin_login(self):
        """Attempt to login as admin user"""
        try:
            # First get the login page to extract CSRF token if needed
            login_page = self.session.get(f"{BASE_URL}/admin/login")
            
            # Attempt login with admin credentials
            login_data = {
                'username': 'admin',
                'password': 'admin123'
            }
            
            response = self.session.post(f"{BASE_URL}/admin/login", data=login_data)
            
            # Check if login was successful (should redirect to dashboard)
            if response.status_code == 302:
                # Try to access dashboard after login
                dashboard_response = self.session.get(f"{BASE_URL}/admin/dashboard")
                success = dashboard_response.status_code == 200
                self.log_result("Admin Login Success", success)
                return success
            else:
                self.log_result("Admin Login Success", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_result("Admin Login Success", False, str(e))
            return False

    def test_admin_authenticated_pages(self):
        """Test admin pages when authenticated"""
        if self.attempt_admin_login():
            admin_pages = [
                ("/admin/dashboard", "Dashboard"),
                ("/admin/users", "Users Management"),
                ("/admin/system-info", "System Info"),
                ("/admin/settings", "Settings"),
                ("/admin/export", "Export"),
                ("/admin/reports", "Reports"),
                ("/admin/requests", "Requests")
            ]
            
            for route, page_name in admin_pages:
                try:
                    response = self.session.get(f"{BASE_URL}{route}")
                    success = response.status_code == 200
                    
                    if success and response.status_code == 200:
                        # Check for template errors in the content
                        content = response.text.lower()
                        has_template_error = ('templatenotfound' in content or 
                                            'jinja2.exceptions' in content or 
                                            'undefinederror' in content)
                        success = not has_template_error
                        
                    self.log_result(f"Admin {page_name} Page", success)
                except Exception as e:
                    self.log_result(f"Admin {page_name} Page", False, str(e))

    def test_template_inheritance(self):
        """Test that templates properly extend base templates"""
        try:
            # Test a page that should load and check for base template elements
            response = self.session.get(f"{BASE_URL}/")
            if response.status_code == 200:
                content = response.text
                has_bootstrap = 'bootstrap' in content.lower()
                has_jquery = 'jquery' in content.lower() 
                has_navbar = 'navbar' in content.lower() or 'nav' in content.lower()
                
                template_structure_ok = has_bootstrap or has_jquery or has_navbar
                self.log_result("Template Inheritance", template_structure_ok)
            else:
                self.log_result("Template Inheritance", False, "Could not load homepage")
        except Exception as e:
            self.log_result("Template Inheritance", False, str(e))

    def run_all_tests(self):
        """Run all tests"""
        print("🚀 Starting Fairgreen Service Management System Tests")
        print("=" * 60)
        
        # Basic connectivity and page tests
        print("\n📋 Basic Page Tests:")
        self.test_homepage()
        self.test_admin_login_page() 
        self.test_admin_dashboard_redirect()
        self.test_inventory_pages()
        self.test_404_handling()
        
        # Template and static file tests
        print("\n🎨 Template and Static File Tests:")
        self.test_template_inheritance()
        self.test_static_files()
        self.test_favicon()
        
        # Admin functionality tests
        print("\n🔧 Admin Functionality Tests:")
        self.test_admin_templates()
        self.test_admin_authenticated_pages()
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        print(f"✅ Tests Passed: {self.test_results['passed']}")
        print(f"❌ Tests Failed: {self.test_results['failed']}")
        print(f"📈 Success Rate: {(self.test_results['passed']/(self.test_results['passed']+self.test_results['failed'])*100):.1f}%")
        
        if self.test_results['errors']:
            print(f"\n🐛 Failed Tests Details:")
            for error in self.test_results['errors']:
                print(f"   • {error}")
        
        print(f"\n⏰ Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return self.test_results['failed'] == 0

def main():
    """Main test function"""
    print("Fairgreen Service Management System - Test Suite")
    print("Testing all fixes for admin and inventory functionality")
    
    # Check if Flask app is running
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        print(f"✅ Flask application is running on {BASE_URL}")
    except requests.exceptions.ConnectionError:
        print(f"❌ ERROR: Flask application is not running on {BASE_URL}")
        print("Please start the Flask application first:")
        print("   python app.py")
        return False
    except Exception as e:
        print(f"❌ ERROR: Could not connect to Flask application: {e}")
        return False
    
    # Run tests
    tester = FairgreenTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎉 All tests passed! The application is working correctly.")
    else:
        print(f"\n⚠️  Some tests failed. Please check the errors above.")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
