#!/usr/bin/env python3
"""
Database migration script to create password_reset_tokens table.
Run this script to add the new table for forgot password functionality.
"""

import sys
import os

# Add the fairgreen directory to the path
sys.path.insert(0, os.path.abspath('.'))

from fairgreen import create_app
from fairgreen.extensions import db
from fairgreen.models import PasswordResetToken

def create_password_reset_table():
    """Create the password_reset_tokens table."""
    app = create_app()
    
    with app.app_context():
        try:
            # Create the table if it doesn't exist
            db.create_all()
            print("✅ Successfully created password_reset_tokens table")
            
            # Verify the table exists
            inspector = db.inspect(db.engine)
            tables = inspector.get_table_names()
            
            if 'password_reset_tokens' in tables:
                print("✅ Table 'password_reset_tokens' confirmed in database")
                
                # Show table schema
                columns = inspector.get_columns('password_reset_tokens')
                print("\n📋 Table schema:")
                for column in columns:
                    print(f"  - {column['name']}: {column['type']}")
                    
            else:
                print("❌ Table 'password_reset_tokens' not found after creation")
                return False
                
        except Exception as e:
            print(f"❌ Error creating table: {e}")
            return False
    
    return True

if __name__ == "__main__":
    print("🔧 Creating password_reset_tokens table for forgot password functionality...")
    print("=" * 70)
    
    success = create_password_reset_table()
    
    if success:
        print("\n✅ Migration completed successfully!")
        print("🎯 You can now use the forgot password functionality.")
    else:
        print("\n❌ Migration failed. Please check the errors above.")
        sys.exit(1)
