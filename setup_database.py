#!/usr/bin/env python3
"""
Setup script to create the MySQL database and tables for the online voting system.
Run this BEFORE starting the backend.
"""

import mysql.connector
from mysql.connector import Error

def setup_database():
    """Create database and tables"""
    
    # Connect to MySQL server (without specifying a database)
    try:
        print("Connecting to MySQL server...")
        connection = mysql.connector.connect(
            host="localhost",
            user="ov_user",
            password="ov_pass123"
        )
        
        if connection.is_connected():
            print("✅ Connected to MySQL server\n")
        
        cursor = connection.cursor()
        
        # Create database
        print("Creating database 'online_voting'...")
        cursor.execute("CREATE DATABASE IF NOT EXISTS online_voting")
        print("✅ Database created\n")
        
        # Use the database
        cursor.execute("USE online_voting")
        print("✅ Using database 'online_voting'\n")
        
        # Create tables
        print("Creating tables...\n")
        
        # VOTER TABLE
        print("  Creating 'voter' table...")
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS voter (
            voter_id INT AUTO_INCREMENT PRIMARY KEY,
            first_name VARCHAR(50),
            last_name VARCHAR(50),
            email VARCHAR(100) UNIQUE,
            age INT,
            address TEXT,
            password VARCHAR(255)
        )
        """)
        print("  ✅ voter table created")
        
        # ADMIN TABLE
        print("  Creating 'admin' table...")
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            admin_id INT AUTO_INCREMENT PRIMARY KEY,
            full_name VARCHAR(100),
            email VARCHAR(100) UNIQUE,
            age INT,
            password VARCHAR(255)
        )
        """)
        print("  ✅ admin table created")
        
        # ELECTION TABLE
        print("  Creating 'election' table...")
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS election (
            election_id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(100),
            status VARCHAR(20),
            start_time DATETIME,
            end_time DATETIME,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        print("  ✅ election table created")
        
        # CANDIDATE TABLE
        print("  Creating 'candidate' table...")
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS candidate (
            candidate_id INT AUTO_INCREMENT PRIMARY KEY,
            election_id INT,
            name VARCHAR(100),
            description TEXT,
            FOREIGN KEY (election_id) REFERENCES election(election_id)
        )
        """)
        print("  ✅ candidate table created")
        
        # VOTE TABLE
        print("  Creating 'vote' table...")
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS vote (
            vote_id INT AUTO_INCREMENT PRIMARY KEY,
            voter_id INT,
            election_id INT,
            candidate_id INT,
            UNIQUE (voter_id, election_id),
            FOREIGN KEY (voter_id) REFERENCES voter(voter_id),
            FOREIGN KEY (candidate_id) REFERENCES candidate(candidate_id)
        )
        """)
        print("  ✅ vote table created")
        
        # PENDING OTP TABLE
        print("  Creating 'pending_otp' table...")
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS pending_otp (
            id INT AUTO_INCREMENT PRIMARY KEY,
            email VARCHAR(100) UNIQUE,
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
        print("  ✅ pending_otp table created")
        
        # PASSWORD RESET TABLE
        print("  Creating 'password_reset' table...")
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS password_reset (
            id INT AUTO_INCREMENT PRIMARY KEY,
            email VARCHAR(100),
            token VARCHAR(128) UNIQUE,
            expires_at DATETIME,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        print("  ✅ password_reset table created")
        
        # Commit all changes
        connection.commit()
        print("\n✅ All tables created successfully!\n")
        
        # Verify tables
        print("Verifying tables...")
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"✅ Database contains {len(tables)} tables:")
        for table in tables:
            print(f"   - {table[0]}")
        
        cursor.close()
        connection.close()
        
        print("\n" + "="*60)
        print("✅ DATABASE SETUP COMPLETE!")
        print("="*60)
        print("\nYou can now run the backend:")
        print("  python backend\\app.py")
        print("\nAnd the test script:")
        print("  python test_admin_flow.py")
        print()
        
        return True
        
    except Error as err:
        if err.errno == 2003:
            print("❌ Cannot connect to MySQL server at localhost:3306")
            print("   Make sure MySQL is running. On Windows:")
            print("   - Open Services (services.msc)")
            print("   - Start 'MySQL80' or similar service")
        elif err.errno == 1045:
            print("❌ MySQL login failed")
            print("   Wrong username/password:")
            print("   user='ov_user', password='ov_pass123'")
            print("   Create this user or update the credentials in this script")
        else:
            print(f"❌ MySQL Error: {err}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("\n" + "="*60)
    print("ONLINE VOTING SYSTEM - DATABASE SETUP")
    print("="*60)
    print()
    
    success = setup_database()
    if not success:
        print("\n❌ Setup failed. Check the errors above.")
        exit(1)
