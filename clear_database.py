#!/usr/bin/env python3
"""
Clear all data from the online voting database.
This will delete all records but keep the table structure intact.
"""

import mysql.connector

def clear_database():
    try:
        db = mysql.connector.connect(
            host="localhost",
            user="ov_user",
            password="ov_pass123",
            database="online_voting"
        )
        
        cursor = db.cursor()
        
        # Order matters due to foreign keys - delete in reverse dependency order
        tables_to_clear = [
            'vote',           # Depends on voter and candidate
            'password_reset', # Depends on email
            'pending_otp',    # Pending registrations
            'candidate',      # Depends on election
            'election',       # Independent
            'voter',          # Independent
            'admin'           # Independent
        ]
        
        print("🗑️  Clearing database tables...\n")
        
        for table in tables_to_clear:
            cursor.execute(f"DELETE FROM {table}")
            deleted_count = cursor.rowcount
            print(f"✓ Cleared '{table}' table ({deleted_count} records deleted)")
        
        db.commit()
        cursor.close()
        db.close()
        
        print("\n✅ Database cleared successfully!")
        print("All tables are now empty. You can register fresh admin and voter accounts.\n")
        
    except mysql.connector.Error as err:
        print(f"❌ Database error: {err}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("ONLINE VOTING SYSTEM - DATABASE CLEANUP")
    print("=" * 60)
    print()
    
    response = input("⚠️  WARNING: This will DELETE all data from the database.\nContinue? (yes/no): ").strip().lower()
    
    if response in ['yes', 'y']:
        clear_database()
    else:
        print("Cancelled.")
