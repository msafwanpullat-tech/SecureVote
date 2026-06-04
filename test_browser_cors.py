#!/usr/bin/env python3
"""Test CORS with explicit Origin header (like a real browser)"""
import requests

BASE_URL = 'http://127.0.0.1:5000'
FRONTEND_ORIGIN = 'http://127.0.0.1:5500'

print("=" * 70)
print("Testing CORS with Frontend Origin Header (like a real browser)")
print("=" * 70)

# Create a session to maintain cookies
session = requests.Session()

# Test 1: Login with Origin header (like browser would send)
print("\n1. POST /api/admin/login (with Origin header)")
response = session.post(
    f'{BASE_URL}/api/admin/login',
    json={'email': 'admin@test.com', 'password': 'AdminPass123!'},
    headers={'Origin': FRONTEND_ORIGIN, 'Content-Type': 'application/json'}
)
print(f"   Status: {response.status_code}")
print(f"   Cookies: {dict(session.cookies)}")
print("   CORS Headers in response:")
for header in ['Access-Control-Allow-Origin', 'Access-Control-Allow-Credentials']:
    print(f"     {header}: {response.headers.get(header)}")

# Test 2: Check-auth with Origin header (should now work!)
print("\n2. GET /api/admin/check-auth (with Origin header and session cookie)")
response = session.get(
    f'{BASE_URL}/api/admin/check-auth',
    headers={'Origin': FRONTEND_ORIGIN}
)
print(f"   Status: {response.status_code}")
print(f"   Response: {response.json()}")
print("   CORS Headers in response:")
for header in ['Access-Control-Allow-Origin', 'Access-Control-Allow-Credentials']:
    print(f"     {header}: {response.headers.get(header)}")

if response.status_code == 200 and response.json().get('authenticated'):
    print("\n✅ SUCCESS: Admin dashboard should now work in the browser!")
else:
    print("\n❌ FAILED: Something is still wrong")
