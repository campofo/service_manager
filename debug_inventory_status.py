#!/usr/bin/env python3

"""Debug script to test inventory status update endpoint."""

import sys
import os
sys.path.insert(0, '/Users/macbook/Desktop/everything/fairgreen')

import json
from fairgreen import create_app, db
from fairgreen.models import User, ServiceRequest, Inventory, InventoryStatus, UserRole
from flask import Flask
from werkzeug.test import Client

def test_inventory_status_update():
    """Test the inventory status update endpoint directly."""
    app = create_app()
    
    with app.app_context():
        # Create a test client
        client = app.test_client()
        
        # First, let's see if we have any inventory items
        items = Inventory.query.limit(5).all()
        print(f"Found {len(items)} inventory items")
        
        if not items:
            print("No inventory items found, creating test data...")
            
            # Create test user (admin)
            admin = User.query.filter_by(email='admin@test.com').first()
            if not admin:
                admin = User(
                    name='Test Admin',
                    email='admin@test.com',
                    phone='1234567890',
                    role=UserRole.ADMIN
                )
                admin.set_password('admin123')
                db.session.add(admin)
                
            # Create client
            client_user = User(
                name='Test Client',
                email='client@test.com', 
                phone='1234567891',
                role=UserRole.CLIENT
            )
            client_user.set_password('client123')
            db.session.add(client_user)
            db.session.flush()
            
            # Create service request
            service_request = ServiceRequest(
                client_id=client_user.id,
                equipment_name='Test Laptop',
                serial_number='TEST123456',
                fault_description='Test fault'
            )
            db.session.add(service_request)
            db.session.flush()
            
            # Create inventory item
            inventory_item = Inventory(
                service_request_id=service_request.id,
                equipment_name='Test Laptop',
                serial_number='TEST123456',
                status=InventoryStatus.UNDER_REPAIR
            )
            db.session.add(inventory_item)
            db.session.commit()
            
            items = [inventory_item]
            
        # Test with first item
        test_item = items[0]
        print(f"Testing with item ID: {test_item.id}")
        print(f"Current status: {test_item.status.value}")
        
        # Login as admin first
        login_response = client.post('/login', data={
            'email': 'admin@fairgreenlimited.com',
            'password': 'admin123'
        }, follow_redirects=True)
        
        print(f"Login response status: {login_response.status_code}")
        
        # Now try the status update
        test_data = {
            'status': 'Returned',
            'notes': 'Debug test update'
        }
        
        print(f"Sending POST to /inventory/item/{test_item.id}/update-status")
        print(f"Data: {test_data}")
        
        response = client.post(
            f'/inventory/item/{test_item.id}/update-status',
            json=test_data,
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"Response status: {response.status_code}")
        print(f"Response headers: {dict(response.headers)}")
        print(f"Response data: {response.get_data(as_text=True)}")
        
        if response.status_code == 200:
            try:
                response_data = response.get_json()
                print(f"JSON response: {response_data}")
            except:
                print("Response is not JSON")
        
        # Check the item status after update
        db.session.refresh(test_item)
        print(f"Item status after update: {test_item.status.value}")

def test_enum_values():
    """Test the enum values directly."""
    print("\n=== Testing Enum Values ===")
    print(f"InventoryStatus.UNDER_REPAIR.value: '{InventoryStatus.UNDER_REPAIR.value}'")
    print(f"InventoryStatus.RETURNED.value: '{InventoryStatus.RETURNED.value}'")
    
    # Test validation logic
    valid_statuses = [InventoryStatus.UNDER_REPAIR.value, InventoryStatus.RETURNED.value]
    print(f"Valid statuses: {valid_statuses}")
    
    test_values = ['Under Repair', 'Returned', 'under repair', 'returned']
    for test_val in test_values:
        is_valid = test_val in valid_statuses
        print(f"'{test_val}' is valid: {is_valid}")

if __name__ == '__main__':
    print("🔧 Debug: Testing inventory status update endpoint")
    print("=" * 50)
    
    test_enum_values()
    print("\n" + "=" * 50)
    test_inventory_status_update()
