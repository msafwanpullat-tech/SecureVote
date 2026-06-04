"""Utility script to add the missing election_id foreign key to the vote table.

This mirrors the change made in db.create_tables() earlier. Running the script
will ALTER the existing table if the constraint is absent, so developers don't
have to drop and recreate the whole database.

Usage: python fix_vote_foreign_key.py
"""

from backend.db import get_db

if __name__ == "__main__":
    db = get_db()
    cursor = db.cursor()

    try:
        print("Checking for existing election_id foreign key on vote table...")
        cursor.execute(
            """
            SELECT CONSTRAINT_NAME
            FROM information_schema.KEY_COLUMN_USAGE
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'vote'
              AND COLUMN_NAME = 'election_id'
              AND REFERENCED_TABLE_NAME = 'election'
            """
        )
        if cursor.fetchone():
            print("Foreign key already exists; nothing to do.")
        else:
            print("Adding foreign key constraint to vote.election_id...")
            cursor.execute(
                """
                ALTER TABLE vote
                ADD CONSTRAINT fk_vote_election
                FOREIGN KEY (election_id) REFERENCES election(election_id)
                """
            )
            db.commit()
            print("Constraint added successfully.")
    except Exception as e:
        print(f"Error while updating vote table: {e}")
    finally:
        cursor.close()
        db.close()
