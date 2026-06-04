#!/usr/bin/env python3
"""Create a test admin account directly in the database"""
import hashlib
from backend.db import get_db

# Test credentials
email = "admin@test.com"
password = "AdminPass123!"
name = "Test Admin"
age = 30

# Hash the password
hashed = hashlib.sha256(password.encode()).hexdigest()

try:
    db = get_db()
    cursor = db.cursor()
    
    # Check if admin already exists
    cursor.execute("SELECT admin_id FROM admin WHERE email=%s", (email,))
    if cursor.fetchone():
        print(f"Admin with email {email} already exists. Deleting...")
        cursor.execute("DELETE FROM admin WHERE email=%s", (email,))
        db.commit()
    
    # Insert new admin
    cursor.execute("""
        INSERT INTO admin (full_name, email, age, password)
        VALUES (%s, %s, %s, %s)
    """, (name, email, age, hashed))
    db.commit()
    
    admin_id = cursor.lastrowid
    print(f"✅ Admin created successfully!")
    print(f"  Admin ID: {admin_id}")
    print(f"  Email: {email}")
    print(f"  Password: {password}")
    print(f"  Name: {name}")
    print(f"\nYou can now login with these credentials.")
    
    cursor.close()
    db.close()
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
