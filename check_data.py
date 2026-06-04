#!/usr/bin/env python
import sys
sys.path.insert(0, 'backend')
from db import get_db

db = get_db()
cursor = db.cursor(dictionary=True)

# Check admins
cursor.execute('SELECT admin_id, email FROM admin')
admins = cursor.fetchall()
print('=== ADMINS ===')
for a in admins:
    print(f'  ID: {a["admin_id"]}, Email: {a["email"]}')

# Check elections
cursor.execute('SELECT election_id, admin_id, title FROM election')
elections = cursor.fetchall()
print('\n=== ELECTIONS ===')
for e in elections:
    print(f'  ID: {e["election_id"]}, Admin: {e["admin_id"]}, Title: {e["title"]}')

# Check candidates
cursor.execute('SELECT COUNT(*) as cnt FROM candidate')
count = cursor.fetchone()
print(f'\n=== CANDIDATES: {count["cnt"]} total ===')

# Check voters by admin
cursor.execute('SELECT admin_id, COUNT(*) as cnt FROM voter GROUP BY admin_id')
voters = cursor.fetchall()
print(f'\n=== VOTERS BY ADMIN ===')
for v in voters:
    print(f'  Admin {v["admin_id"]}: {v["cnt"]} voters')

# Check votes
cursor.execute('SELECT COUNT(*) as cnt FROM vote')
count = cursor.fetchone()
print(f'\n=== VOTES: {count["cnt"]} total ===')

cursor.close()
db.close()
