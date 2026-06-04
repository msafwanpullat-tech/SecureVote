from backend.db import get_db

db = get_db()
cursor = db.cursor()
cursor.execute("SELECT admin_id, email, full_name FROM admin")
admins = cursor.fetchall()
print("Admins in database:")
for admin in admins:
    print(f"  ID: {admin[0]}, Email: {admin[1]}, Name: {admin[2]}")
if not admins:
    print("  No admins found!")
cursor.close()
db.close()
