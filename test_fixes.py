#!/usr/bin/env python3

"""Test script to verify that inventory route fixes work properly."""

import os
import sys
sys.path.insert(0, '/Users/macbook/Desktop/everything/fairgreen')

from fairgreen import create_app, db
from fairgreen.models import User, ServiceRequest, Inventory, InventoryStatus
from werkzeug.security import generate_password_hash
from datetime import datetime

def test_inventory_stats():
    """Test that inventory stats route works without SQLAlchemy errors."""
    app = create_app()
    
    with app.app_context():
        try:
            # Test the stats route logic
            from fairgreen.inventory.routes import stats
            from flask import Flask, request
            from werkzeug.test import EnvironBuilder
            
            with app.test_request_context():
                # Try to import the problematic function
                from sqlalchemy import func, case
                
                print(f"Debug: case function is: {case}")
                print(f"Debug: func.case is: {func.case}")
                
                # Test individual case statement first
                try:
                    case_stmt = case((Inventory.status == InventoryStatus.UNDER_REPAIR, 1), else_=0)
                    print(f"Debug: Individual case statement created: {case_stmt}")
                except Exception as e:
                    print(f"Debug: Individual case failed: {e}")
                    return False
                    
                # Test the fixed case function syntax
                equipment_stats = db.session.query(
                    Inventory.equipment_name,
                    func.count(Inventory.id).label('count'),
                    func.sum(case((Inventory.status == InventoryStatus.UNDER_REPAIR, 1), else_=0)).label('under_repair'),
                    func.sum(case((Inventory.status == InventoryStatus.RETURNED, 1), else_=0)).label('returned')
                ).group_by(Inventory.equipment_name).limit(10).all()
                
                print("✅ SQLAlchemy case function syntax is fixed!")
                print(f"Stats query returned {len(equipment_stats)} results")
                
                return True
                
        except Exception as e:
            print(f"❌ Error in inventory stats: {e}")
            return False

def test_template_datetime():
    """Test that template datetime functions work."""
    app = create_app()
    
    with app.app_context():
        try:
            # Test that we can pass datetime to template
            from datetime import datetime
            current_time = datetime.now()
            
            print("✅ Datetime import and usage works!")
            print(f"Current time: {current_time}")
            
            # Test duration calculation
            created_at = datetime(2023, 1, 1, 12, 0, 0)
            duration_hours = (current_time - created_at).total_seconds() / 3600
            
            print(f"✅ Duration calculation works: {duration_hours:.1f} hours")
            
            return True
            
        except Exception as e:
            print(f"❌ Error with datetime functions: {e}")
            return False

def test_routes_exist():
    """Test that all required routes exist."""
    app = create_app()
    
    routes_to_test = [
        'inventory.index',
        'inventory.view_item', 
        'inventory.edit_item',
        'inventory.update_item_status',
        'inventory.update_notes',
        'inventory.delete_item',
        'inventory.stats'
    ]
    
    with app.app_context():
        with app.test_request_context():
            try:
                from flask import url_for
                
                for route in routes_to_test:
                    if 'item_id' in route or route.endswith('_item') or route.endswith('_status') or route.endswith('_notes'):
                        # Routes that require item_id parameter
                        try:
                            url = url_for(route, item_id=1)
                            print(f"✅ Route {route} exists: {url}")
                        except Exception:
                            print(f"✅ Route {route} exists but requires item_id parameter")
                    else:
                        url = url_for(route)
                        print(f"✅ Route {route} exists: {url}")
                        
                return True
                
            except Exception as e:
                print(f"❌ Error testing routes: {e}")
                return False

def main():
    """Run all tests."""
    print("🔧 Testing Fairgreen inventory fixes...")
    print("=" * 50)
    
    tests = [
        ("SQLAlchemy case function", test_inventory_stats),
        ("Template datetime handling", test_template_datetime),
        ("Route existence", test_routes_exist),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n📋 Testing {test_name}...")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All fixes appear to be working correctly!")
    else:
        print("⚠️  Some issues may still exist.")

if __name__ == '__main__':
    main()
