"""Migration helper: ensure election table has start_time and end_time columns.

Running this script will alter the election table in-place if those columns
are missing. It is safe to call multiple times.
"""

from backend.db import get_db

if __name__ == "__main__":
    db = get_db()
    cursor = db.cursor()
    try:
        print("Ensuring election.start_time and end_time columns exist...")
        # check schema for each column and add if missing
        for col in ("start_time", "end_time"):
            cursor.execute(
                """
                SELECT COLUMN_NAME FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = 'election'
                  AND COLUMN_NAME = %s
                """, (col,)
            )
            if not cursor.fetchone():
                print(f"Adding missing column {col}...")
                cursor.execute(f"ALTER TABLE election ADD COLUMN {col} DATETIME")
        db.commit()
        print("Done.")
    except Exception as e:
        print(f"Encountered error while altering election table: {e}")
    finally:
        cursor.close()
        db.close()
