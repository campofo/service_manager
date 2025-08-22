#!/usr/bin/env python3
"""
Test script for forgot password functionality.
This script tests the complete password reset flow.
"""

import sys
import os

# Add the fairgreen directory to the path
sys.path.insert(0, os.path.abspath('.'))

from fairgreen import create_app
from fairgreen.extensions import db
from fairgreen.models import User, PasswordResetToken
from datetime import datetime, timedelta

def test_forgot_password_functionality():
    """Test the complete forgot password flow."""
    app = create_app()
    
    with app.app_context():
        try:
            print("🧪 Testing forgot password functionality...")
            print("=" * 50)
            
            # Test 1: Create a test user
            print("\n1️⃣ Creating test user...")
            test_email = "test@example.com"
            
            # Remove any existing test user
            existing_user = User.query.filter_by(email=test_email).first()
            if existing_user:
                db.session.delete(existing_user)
                db.session.commit()
            
            # Create new test user
            test_user = User(
                name="Test User",
                email=test_email,
                phone="1234567890",
                role="Client"
            )
            test_user.set_password("TestPassword123")
            db.session.add(test_user)
            db.session.commit()
            print(f"✅ Test user created: {test_user.email}")
            
            # Test 2: Generate reset token
            print("\n2️⃣ Testing token generation...")
            token = test_user.generate_reset_token()
            print(f"✅ Reset token generated: {token[:8]}...")
            
            # Verify token in database
            reset_token_record = PasswordResetToken.query.filter_by(token=token).first()
            if reset_token_record:
                print(f"✅ Token saved to database with expiry: {reset_token_record.expires_at}")
            else:
                print("❌ Token not found in database")
                return False
            
            # Test 3: Token validation
            print("\n3️⃣ Testing token validation...")
            verified_user = User.verify_reset_token(token)
            if verified_user and verified_user.id == test_user.id:
                print("✅ Token verification successful")
            else:
                print("❌ Token verification failed")
                return False
            
            # Test 4: Password reset
            print("\n4️⃣ Testing password reset...")
            old_password_hash = test_user.password_hash
            new_password = "NewPassword456"
            
            # Reset password
            test_user.set_password(new_password)
            reset_token_record.mark_as_used()
            
            # Verify password changed
            if test_user.password_hash != old_password_hash:
                print("✅ Password hash updated")
            else:
                print("❌ Password hash not updated")
                return False
            
            # Verify new password works
            if test_user.check_password(new_password):
                print("✅ New password verification successful")
            else:
                print("❌ New password verification failed")
                return False
            
            # Test 5: Token usage validation
            print("\n5️⃣ Testing used token validation...")
            verified_user_again = User.verify_reset_token(token)
            if verified_user_again is None:
                print("✅ Used token correctly rejected")
            else:
                print("❌ Used token was accepted (security issue)")
                return False
            
            # Test 6: Expired token
            print("\n6️⃣ Testing expired token...")
            expired_token = test_user.generate_reset_token()
            
            # Manually expire the token
            expired_token_record = PasswordResetToken.query.filter_by(token=expired_token).first()
            expired_token_record.expires_at = datetime.utcnow() - timedelta(hours=1)
            db.session.commit()
            
            verified_expired_user = User.verify_reset_token(expired_token)
            if verified_expired_user is None:
                print("✅ Expired token correctly rejected")
            else:
                print("❌ Expired token was accepted (security issue)")
                return False
            
            # Test 7: Multiple tokens (should invalidate old ones)
            print("\n7️⃣ Testing multiple token generation...")
            token1 = test_user.generate_reset_token()
            token2 = test_user.generate_reset_token()  # Should invalidate token1
            
            # Check that only token2 is valid
            if User.verify_reset_token(token1) is None and User.verify_reset_token(token2) is not None:
                print("✅ Old tokens correctly invalidated when new one is generated")
            else:
                print("❌ Multiple token handling failed")
                return False
            
            # Cleanup
            print("\n🧹 Cleaning up test data...")
            db.session.delete(test_user)
            db.session.commit()
            print("✅ Test user and tokens cleaned up")
            
            return True
            
        except Exception as e:
            print(f"❌ Test failed with error: {e}")
            import traceback
            traceback.print_exc()
            return False

def test_database_schema():
    """Test that the database schema is correct."""
    app = create_app()
    
    with app.app_context():
        try:
            print("\n🗄️ Testing database schema...")
            
            # Check if table exists
            inspector = db.inspect(db.engine)
            tables = inspector.get_table_names()
            
            if 'password_reset_tokens' not in tables:
                print("❌ password_reset_tokens table not found")
                print("💡 Run: python create_password_reset_table.py")
                return False
            
            # Check table columns
            columns = inspector.get_columns('password_reset_tokens')
            column_names = [col['name'] for col in columns]
            
            required_columns = ['id', 'user_id', 'token', 'expires_at', 'used_at', 'created_at']
            missing_columns = [col for col in required_columns if col not in column_names]
            
            if missing_columns:
                print(f"❌ Missing columns: {missing_columns}")
                return False
            
            print("✅ Database schema is correct")
            return True
            
        except Exception as e:
            print(f"❌ Schema test failed: {e}")
            return False

if __name__ == "__main__":
    print("🔐 Testing Forgot Password Functionality")
    print("=" * 70)
    
    # Test database schema first
    schema_ok = test_database_schema()
    if not schema_ok:
        print("\n❌ Database schema test failed. Fix schema issues first.")
        sys.exit(1)
    
    # Test forgot password functionality
    success = test_forgot_password_functionality()
    
    print("\n" + "=" * 70)
    if success:
        print("🎉 All forgot password tests passed!")
        print("\n✅ Features working:")
        print("  - Password reset token generation")
        print("  - Token validation and expiry")
        print("  - Password reset functionality")
        print("  - Security measures (used/expired tokens)")
        print("  - Token cleanup and invalidation")
        print("\n🌐 Web routes available:")
        print("  - /auth/forgot-password (request reset)")
        print("  - /auth/reset-password/<token> (reset form)")
    else:
        print("❌ Some tests failed. Check the output above for details.")
        sys.exit(1)
