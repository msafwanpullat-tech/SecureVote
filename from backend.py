from backend.db import get_db
db = get_db()
cur = db.cursor()
try:
    cur.execute("ALTER TABLE candidate ADD COLUMN description TEXT")
except Exception:
    pass    # column already exists
db.close()