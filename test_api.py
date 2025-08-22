#!/usr/bin/env python3
"""
Test script for Fairgreen Service Management API

This script demonstrates the API functionality including:
- Authentication (login/logout)
- Service request CRUD operations
- Inventory management
- Error handling

Usage:
    python test_api.py
"""

import requests
import json
import time


class APITester:
    def __init__(self, base_url="http://localhost:5001/api/v1"):
        self.base_url = base_url
        self.token = None
        self.refresh_token = None
    
    def login(self, email="admin@fairgreenlimited.com", password="admin123"):
        """Login and get JWT token."""
        url = f"{self.base_url}/login"
        data = {"email": email, "password": password}
        
        response = requests.post(url, json=data)
        if response.status_code == 200:
            token_data = response.json()
            self.token = token_data['access_token']
            self.refresh_token = token_data['refresh_token']
            print("✓ Login successful")
            return True
        else:
            print(f"✗ Login failed: {response.status_code} - {response.text}")
            return False
    
    def get_headers(self):
        """Get authorization headers."""
        return {"Authorization": f"Bearer {self.token}"}
    
    def test_docs(self):
        """Test API documentation endpoint."""
        url = f"{self.base_url}/docs"
        response = requests.get(url)
        
        if response.status_code == 200:
            print("✓ API documentation accessible")
            return True
        else:
            print(f"✗ Documentation failed: {response.status_code}")
            return False
    
    def test_me_endpoint(self):
        """Test current user endpoint."""
        url = f"{self.base_url}/me"
        response = requests.get(url, headers=self.get_headers())
        
        if response.status_code == 200:
            user_data = response.json()
            print(f"✓ Current user: {user_data['name']} ({user_data['role']})")
            return True
        else:
            print(f"✗ Get current user failed: {response.status_code}")
            return False
    
    def test_create_service_request(self):
        """Test creating a service request."""
        url = f"{self.base_url}/requests"
        data = {
            "client_name": "Jane Smith",
            "client_email": "jane@example.com",
            "client_phone": "0241234567",
            "equipment_name": "HP Printer",
            "serial_number": "HP987654321",
            "fault_description": "Paper jam and print quality issues",
            "service_agreement": True,
            "category_id": 1,
            "notes": "Client mentioned it started after power outage"
        }
        
        response = requests.post(url, json=data, headers=self.get_headers())
        if response.status_code == 201:
            request_data = response.json()
            print(f"✓ Service request created: #{request_data['id']} for {request_data['client']['name']}")
            return request_data['id']
        else:
            print(f"✗ Create service request failed: {response.status_code} - {response.text}")
            return None
    
    def test_list_service_requests(self):
        """Test listing service requests."""
        url = f"{self.base_url}/requests"
        response = requests.get(url, headers=self.get_headers())
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Listed {len(data['data'])} service requests (Total: {data['meta']['total']})")
            return data['data']
        else:
            print(f"✗ List service requests failed: {response.status_code}")
            return []
    
    def test_update_service_status(self, request_id, status="Completed"):
        """Test updating service request status."""
        url = f"{self.base_url}/requests/{request_id}/status"
        data = {"status": status}
        
        response = requests.put(url, json=data, headers=self.get_headers())
        if response.status_code == 200:
            print(f"✓ Service request #{request_id} status updated to {status}")
            return True
        else:
            print(f"✗ Update status failed: {response.status_code} - {response.text}")
            return False
    
    def test_inventory_endpoints(self):
        """Test inventory endpoints."""
        # List inventory
        url = f"{self.base_url}/inventory"
        response = requests.get(url, headers=self.get_headers())
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Listed {len(data['data'])} inventory items")
            
            # Test inventory stats
            stats_url = f"{self.base_url}/inventory/stats"
            stats_response = requests.get(stats_url, headers=self.get_headers())
            
            if stats_response.status_code == 200:
                stats = stats_response.json()
                print(f"✓ Inventory stats: {stats['total_items']} total, {stats['status_breakdown']['under_repair']} under repair")
                return True
        
        print(f"✗ Inventory tests failed: {response.status_code}")
        return False
    
    def test_search_and_filtering(self):
        """Test search and filtering functionality."""
        # Test search in service requests
        url = f"{self.base_url}/requests?search=Jane"
        response = requests.get(url, headers=self.get_headers())
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Search functionality working: found {len(data['data'])} results for 'Jane'")
            return True
        else:
            print(f"✗ Search failed: {response.status_code}")
            return False
    
    def test_error_handling(self):
        """Test API error handling."""
        # Test unauthorized access
        url = f"{self.base_url}/requests"
        response = requests.get(url)  # No token
        
        if response.status_code == 401:
            print("✓ Unauthorized access properly blocked")
            
            # Test invalid token
            headers = {"Authorization": "Bearer invalid_token"}
            response = requests.get(url, headers=headers)
            
            if response.status_code == 401:
                print("✓ Invalid token properly rejected")
                return True
        
        print("✗ Error handling tests failed")
        return False
    
    def run_all_tests(self):
        """Run all API tests."""
        print("🧪 Starting Fairgreen API Tests")
        print("=" * 50)
        
        # Test basic connectivity
        if not self.test_docs():
            return False
        
        # Test authentication
        if not self.login():
            return False
        
        if not self.test_me_endpoint():
            return False
        
        # Test service request operations
        request_id = self.test_create_service_request()
        if not request_id:
            return False
        
        if not self.test_list_service_requests():
            return False
        
        if not self.test_update_service_status(request_id):
            return False
        
        # Test inventory operations
        if not self.test_inventory_endpoints():
            return False
        
        # Test search and filtering
        if not self.test_search_and_filtering():
            return False
        
        # Test error handling
        if not self.test_error_handling():
            return False
        
        print("\n" + "=" * 50)
        print("🎉 All API tests passed successfully!")
        return True


if __name__ == "__main__":
    print("Fairgreen Service Management API Test Suite")
    print("Make sure the Flask app is running on port 5001")
    print("Run: FLASK_APP=fairgreen python -m flask run --port 5001")
    print()
    
    try:
        tester = APITester()
        tester.run_all_tests()
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to API server. Make sure Flask app is running.")
    except Exception as e:
        print(f"✗ Test failed with error: {e}")
