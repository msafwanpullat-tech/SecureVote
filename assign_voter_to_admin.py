import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="ov_user",
    password="ov_pass123",
    database="online_voting"
)
cursor = conn.cursor()

# Update the voter to assign them to admin ID 11
cursor.execute('UPDATE voter SET admin_id = 11 WHERE voter_id = 1')
conn.commit()

print("✓ Voter assigned to admin successfully!")

# Verify the change
cursor.execute('SELECT voter_id, admin_id, first_name, last_name, email FROM voter WHERE voter_id = 1')
voter = cursor.fetchone()
print(f"Updated voter - ID: {voter[0]}, Admin ID: {voter[1]}, Name: {voter[2]} {voter[3]}, Email: {voter[4]}")

cursor.close()
conn.close()
