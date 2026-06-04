import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="ov_user",
    password="ov_pass123",
    database="online_voting"
)
cursor = conn.cursor(dictionary=True)

print("\n=== ADMIN ACCOUNTS ===")
cursor.execute('SELECT admin_id, email, full_name FROM admin')
admins = cursor.fetchall()
for admin in admins:
    print(f"Admin ID: {admin['admin_id']}, Email: {admin['email']}, Name: {admin['full_name']}")

print("\n=== VOTERS ===")
cursor.execute('SELECT voter_id, admin_id, first_name, last_name, email FROM voter')
voters = cursor.fetchall()
for voter in voters:
    print(f"Voter ID: {voter['voter_id']}, Admin ID: {voter['admin_id']}, Name: {voter['first_name']} {voter['last_name']}, Email: {voter['email']}")

cursor.close()
conn.close()
