#!/usr/bin/env python3
"""
Fix admin registration by recreating pending_otp table without UNIQUE constraint
"""

import mysql.connector

def fix_pending_otp_table():
    """Drop and recreate pending_otp table without UNIQUE constraint on email"""
    
    try:
        print("Connecting to MySQL...")
        connection = mysql.connector.connect(
            host="localhost",
            user="ov_user",
            password="ov_pass123",
            database="online_voting"
        )
        
        if connection.is_connected():
            print("✅ Connected to MySQL\n")
        
        cursor = connection.cursor()
        
        # Drop the old pending_otp table if it exists
        print("Dropping old pending_otp table...")
        cursor.execute("DROP TABLE IF EXISTS pending_otp")
        print("✅ Old table dropped\n")
        
        # Create the new pending_otp table WITHOUT UNIQUE constraint on email
        print("Creating new pending_otp table...")
        cursor.execute("""
        CREATE TABLE pending_otp (
            id INT AUTO_INCREMENT PRIMARY KEY,
            email VARCHAR(100),
            otp VARCHAR(6),
            first_name VARCHAR(50),
            last_name VARCHAR(50),
            age INT,
            address TEXT,
            password VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at DATETIME
        )
        """)
        
        connection.commit()
        print("✅ New pending_otp table created successfully\n")
        
        cursor.close()
        connection.close()
        
        print("✅ Database fix complete! Admin registration should now work properly.")
        
    except mysql.connector.Error as err:
        print(f"❌ Database error: {err}")
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    fix_pending_otp_table()
