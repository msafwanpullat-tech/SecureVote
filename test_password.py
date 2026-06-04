#!/usr/bin/env python3
"""Test admin login - verify email/password exist and match"""
import hashlib
from backend.db import get_db

# Test credentials
test_email = "test_admin@example.com"
test_password = "TestPass123!@"  # Sample password with all required chars

# Hash the password
hashed = hashlib.sha256(test_password.encode()).hexdigest()

try:
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    # Check what password hash is stored for test admin
    print(f"Checking stored password for {test_email}...")
    cursor.execute('SELECT email, full_name, password FROM admin WHERE email=%s', (test_email,))
    admin = cursor.fetchone()
    
    if admin:
        print(f"Found admin: {admin['full_name']}")
        print(f"Stored password hash: {admin['password'][:16]}...")
        print(f"Your test hash:       {hashed[:16]}...")
        
        if admin['password'] == hashed:
            print("\n✅ Password MATCHES!")
        else:
            print("\n❌ Password DOES NOT MATCH")
            print("\nTo login, you need the password that was hashed during registration.")
            print("Since we don't know what password was used, let's test the login endpoint directly...")
    else:
        print(f"❌ Admin not found with email: {test_email}")
    
    cursor.close()
    db.close()
except Exception as e:
    print(f"Error: {e}")
