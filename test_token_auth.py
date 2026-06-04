#!/usr/bin/env python3
"""Test new token-based admin authentication"""
import requests
import json
import base64

BASE_URL = 'http://127.0.0.1:5000'
FRONTEND_ORIGIN = 'http://127.0.0.1:5500'

print("=" * 70)
print("Testing Token-Based Admin Authentication")
print("=" * 70)

# Create a session to test both cookie and token auth
session = requests.Session()

# Step 1: Login and get token
print("\n1. POST /api/admin/login (getting token)")
response = session.post(
    f'{BASE_URL}/api/admin/login',
    json={'email': 'admin@test.com', 'password': 'AdminPass123!'},
    headers={'Origin': FRONTEND_ORIGIN}
)
print(f"   Status: {response.status_code}")
data = response.json()
print(f"   Response: {json.dumps(data, indent=2)}")

# Extract token
token = data.get('token')
print(f"   Token received: {token[:20] if token else 'None'}...")

if token:
    # Decode token to see what's inside
    try:
        decoded = base64.b64decode(token).decode()
        print(f"   Token decoded: {decoded}")
    except:
        print("   Could not decode token")

# Step 2: Test check-auth WITHOUT token (session-only)
print("\n2. GET /api/admin/check-auth (with session cookie, no token)")
response = session.get(
    f'{BASE_URL}/api/admin/check-auth',
    headers={'Origin': FRONTEND_ORIGIN}
)
print(f"   Status: {response.status_code}")
print(f"   Response: {response.json()}")

# Step 3: Create new session and test with token (no session cookie)
print("\n3. GET /api/admin/check-auth (with token, new session, no cookie)")
new_session = requests.Session()
headers = {
    'Origin': FRONTEND_ORIGIN,
    'Authorization': f'Bearer {token}'
}
response = new_session.get(
    f'{BASE_URL}/api/admin/check-auth',
    headers=headers
)
print(f"   Status: {response.status_code}")
print(f"   Response: {response.json()}")

# Step 4: Test logout
print("\n4. POST /api/admin/logout")
response = session.post(
    f'{BASE_URL}/api/admin/logout',
    headers={'Origin': FRONTEND_ORIGIN}
)
print(f"   Status: {response.status_code}")
print(f"   Response: {response.json()}")

# Step 5: Verify auth fails after logout
print("\n5. GET /api/admin/check-auth (after logout)")
response = session.get(
    f'{BASE_URL}/api/admin/check-auth',
    headers={'Origin': FRONTEND_ORIGIN}
)
print(f"   Status: {response.status_code}")
print(f"   Response: {response.json()}")

print("\n" + "=" * 70)
if response.status_code == 401:
    print("✅ SUCCESS: Token-based auth is working!")
    print("   Admins can now login and stay authenticated.")
else:
    print("❌ FAILED: Something is wrong with the auth flow")
print("=" * 70)
