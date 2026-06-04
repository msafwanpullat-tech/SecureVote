#!/usr/bin/env python3
"""Test admin login with known credentials"""
import hashlib
from backend.db import get_db

# Known test credentials from test_admin_register.py
test_email = "testadmin123@gmail.com"
test_password = "TestPass123@"

# Hash the password the same way the backend does
hashed = hashlib.sha256(test_password.encode()).hexdigest()

try:
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    # Test the login query
    cursor.execute(
        "SELECT admin_id, full_name FROM admin WHERE email=%s AND password=%s",
        (test_email, hashed)
    )
    admin = cursor.fetchone()
    
    if admin:
        print(f"✅ LOGIN WOULD SUCCEED!")
        print(f"   Admin ID: {admin['admin_id']}")
        print(f"   Name: {admin['full_name']}")
    else:
        # Check if email exists with wrong password
        cursor.execute('SELECT admin_id, full_name FROM admin WHERE email=%s', (test_email,))
        admin_exists = cursor.fetchone()
        
        if admin_exists:
            print(f"❌ Email exists but password is WRONG")
            print(f"   This admin exists: {admin_exists['full_name']}")
        else:
            print(f"❌ This admin doesn't exist yet")
            print(f"   You need to register this admin first via admin_register.html")
    
    cursor.close()
    db.close()
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
