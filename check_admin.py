#!/usr/bin/env python3
from backend.db import get_db

try:
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute('SELECT email, full_name FROM admin')
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    
    if rows:
        print(f"Found {len(rows)} admin(s):")
        for row in rows:
            print(f"  - {row['email']} ({row['full_name']})")
    else:
        print("No admins in database - you need to register first!")
except Exception as e:
    print(f"Error: {e}")
