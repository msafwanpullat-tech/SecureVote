import mysql.connector

# Connect to database
db = mysql.connector.connect(
    host="localhost",
    user="ov_user",
    password="ov_pass123",
    database="online_voting"
)

cursor = db.cursor()

# Show all tables
print("=== TABLES IN DATABASE ===")
cursor.execute("SHOW TABLES;")
tables = cursor.fetchall()
for table in tables:
    print(f"  - {table[0]}")

# Check pending_otp table structure
print("\n=== PENDING_OTP TABLE STRUCTURE ===")
try:
    cursor.execute("DESC pending_otp;")
    columns = cursor.fetchall()
    for col in columns:
        print(f"  {col}")
except Exception as e:
    print(f"  ERROR: {e}")

# Check pending_otp data
print("\n=== PENDING_OTP DATA ===")
try:
    cursor.execute("SELECT * FROM pending_otp;")
    rows = cursor.fetchall()
    if rows:
        for row in rows:
            print(f"  {row}")
    else:
        print("  (no records)")
except Exception as e:
    print(f"  ERROR: {e}")

cursor.close()
db.close()
