#!/usr/bin/env python3

"""Debug script to test admin dashboard functionality."""

import sys
sys.path.insert(0, '/Users/macbook/Desktop/everything/fairgreen')

from fairgreen import create_app, db
from fairgreen.models import User, ServiceRequest, Inventory, UserRole

def test_dashboard_data():
    """Test if dashboard can load analytics data."""
    app = create_app()
    
    with app.app_context():
        print("🔧 Testing Admin Dashboard Data")
        print("=" * 50)
        
        # Import the dashboard analytics function
        from fairgreen.admin.routes import get_dashboard_analytics
        
        try:
            print("📊 Loading dashboard analytics...")
            analytics = get_dashboard_analytics()
            
            print("\n✅ Analytics loaded successfully!")
            print(f"📈 Basic Stats:")
            print(f"  - Total Users: {analytics['basic_stats']['total_users']}")
            print(f"  - Total Requests: {analytics['basic_stats']['total_requests']}")
            print(f"  - Total Inventory: {analytics['basic_stats']['total_inventory']}")
            print(f"  - Pending Requests: {analytics['basic_stats']['pending_requests']}")
            print(f"  - Completed Requests: {analytics['basic_stats']['completed_requests']}")
            
            print(f"\n👥 User Breakdown:")
            print(f"  - Admin Users: {analytics['user_breakdown']['admin_users']}")
            print(f"  - Officer Users: {analytics['user_breakdown']['officer_users']}")
            print(f"  - Client Users: {analytics['user_breakdown']['client_users']}")
            
            print(f"\n⏱️  Average Service Time: {analytics['avg_service_time_hours']} hours")
            print(f"📅 Monthly Trends: {len(analytics['monthly_trends'])} data points")
            print(f"🔧 Equipment Types: {len(analytics['equipment_breakdown'])} types")
            
            return True
            
        except Exception as e:
            print(f"❌ Error loading analytics: {e}")
            import traceback
            traceback.print_exc()
            return False

def test_dashboard_route():
    """Test the dashboard route directly."""
    app = create_app()
    
    with app.app_context():
        print("\n🌐 Testing Dashboard Route")
        print("=" * 30)
        
        client = app.test_client()
        
        # Try to access dashboard without login (should redirect)
        response = client.get('/admin/dashboard')
        print(f"Dashboard without auth: {response.status_code}")
        
        # Login first
        login_response = client.post('/auth/login', data={
            'email': 'admin@fairgreenlimited.com',
            'password': 'admin123'
        }, follow_redirects=False)
        
        print(f"Login response: {login_response.status_code}")
        
        if login_response.status_code in [200, 302]:
            # Try dashboard again
            response = client.get('/admin/dashboard', follow_redirects=True)
            print(f"Dashboard with auth: {response.status_code}")
            
            if response.status_code == 200:
                content = response.get_data(as_text=True)
                
                # Check for key elements
                if 'Admin Dashboard' in content:
                    print("✅ Dashboard title found")
                else:
                    print("❌ Dashboard title not found")
                
                if 'Total Service Requests' in content:
                    print("✅ Service requests card found")
                else:
                    print("❌ Service requests card not found")
                
                if 'monthlyTrendsChart' in content:
                    print("✅ Charts JavaScript found")
                else:
                    print("❌ Charts JavaScript not found")
                
                # Check for template errors
                if 'analytics.basic_stats.total_requests' in content:
                    print("❌ Template variable not resolved - data not passed correctly")
                    return False
                else:
                    print("✅ Template variables resolved correctly")
                
                return True
            else:
                print(f"❌ Dashboard returned status {response.status_code}")
                return False
        else:
            print("❌ Login failed")
            return False

def check_data_availability():
    """Check if there's actual data in the database."""
    app = create_app()
    
    with app.app_context():
        print("\n📊 Checking Database Data")
        print("=" * 25)
        
        user_count = User.query.count()
        request_count = ServiceRequest.query.count()
        inventory_count = Inventory.query.count()
        
        print(f"Users in DB: {user_count}")
        print(f"Service Requests in DB: {request_count}")
        print(f"Inventory Items in DB: {inventory_count}")
        
        if user_count == 0 and request_count == 0 and inventory_count == 0:
            print("⚠️  Database appears empty - dashboard will show all zeros")
            print("💡 Try running some test data creation or the intake process")
            return False
        else:
            print("✅ Database has data")
            return True

def main():
    print("🔧 Debug: Admin Dashboard Issues")
    print("=" * 40)
    
    # Test in order of complexity
    data_available = check_data_availability()
    analytics_working = test_dashboard_data()
    route_working = test_dashboard_route()
    
    print("\n" + "=" * 40)
    print("📋 Summary:")
    print(f"  Data Available: {'✅' if data_available else '⚠️'}")
    print(f"  Analytics Function: {'✅' if analytics_working else '❌'}")
    print(f"  Dashboard Route: {'✅' if route_working else '❌'}")
    
    if not data_available:
        print("\n💡 Recommendations:")
        print("  1. Create some test data using the intake form")
        print("  2. Or run: flask create-admin to ensure admin user exists")
        print("  3. Add some sample service requests and inventory items")
    
    if not analytics_working:
        print("\n🚨 Critical Issue: Analytics function has errors")
        print("  Check database connection and model relationships")
    
    if not route_working:
        print("\n🚨 Critical Issue: Dashboard route not working")
        print("  Check authentication and template rendering")

if __name__ == '__main__':
    main()
