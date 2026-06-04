from backend.db import get_db

db=get_db()
cur=db.cursor()
cur.execute("SELECT email,otp,expires_at FROM pending_otp WHERE email='codeuser@example.com'")
print(cur.fetchall())
cur.close()
db.close()
