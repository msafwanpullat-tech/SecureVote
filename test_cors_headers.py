#!/usr/bin/env python3
"""Test CORS headers in the responses"""
import requests

BASE_URL = 'http://127.0.0.1:5000'
FRONTEND_ORIGIN = 'http://127.0.0.1:5500'

print("=" * 70)
print("Checking CORS Headers")
print("=" * 70)

# Test 1: Check-auth without origin
print("\n1. GET /api/admin/check-auth (no session)")
response = requests.get(f'{BASE_URL}/api/admin/check-auth')
print("   Response Headers:")
for header, value in response.headers.items():
    if 'access-control' in header.lower() or 'credentials' in header.lower():
        print(f"     {header}: {value}")

# Test 2: Preflight request
print("\n2. OPTIONS /api/admin/check-auth (preflight)")
response = requests.options(
    f'{BASE_URL}/api/admin/check-auth',
    headers={'Origin': FRONTEND_ORIGIN, 'Access-Control-Request-Method': 'GET'}
)
print(f"   Status: {response.status_code}")
print("   Response Headers:")
for header, value in response.headers.items():
    if 'access-control' in header.lower() or 'credentials' in header.lower():
        print(f"     {header}: {value}")

# Test 3: Login with Origin header
print("\n3. POST /api/admin/login (with Origin header)")
response = requests.post(
    f'{BASE_URL}/api/admin/login',
    json={'email': 'admin@test.com', 'password': 'AdminPass123!'},
    headers={'Origin': FRONTEND_ORIGIN}
)
print(f"   Status: {response.status_code}")
print("   Response Headers:")
for header, value in response.headers.items():
    if 'access-control' in header.lower() or 'credentials' in header.lower() or 'set-cookie' in header.lower():
        print(f"     {header}: {value}")
