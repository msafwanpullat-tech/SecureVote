#!/usr/bin/env python3
"""Comprehensive test of admin login and dashboard flow"""
import requests
import time
import json

BASE_URL = 'http://127.0.0.1:5000'
FRONTEND_URL = 'http://127.0.0.1:5500'
FRONTEND_ORIGIN = 'http://127.0.0.1:5500'

print("\n" + "="*70)
print(" ADMIN DASHBOARD LOGIN - COMPREHENSIVE TEST")
print("="*70 + "\n")

# Test 1: Verify servers are running
print("1. Verifying servers are running...")
try:
    # Test backend
    r = requests.get(f'{BASE_URL}/api/test', timeout=2)
    if r.status_code == 200:
        print("   ✅ Backend is running on http://127.0.0.1:5000")
    else:
        print("   ❌ Backend not responding properly")
        exit(1)
except:
    print("   ❌ Backend is not running. Start it with: python backend/app.py")
    exit(1)

try:
    # Test frontend
    r = requests.get(f'{FRONTEND_URL}/admin_login.html', timeout=2)
    if r.status_code == 200:
        print("   ✅ Frontend is running on http://127.0.0.1:5500")
    else:
        print("   ❌ Frontend not responding properly")
        exit(1)
except:
    print("   ❌ Frontend is not running. Start it with: python run_frontend.py")
    exit(1)

# Test 2: Test admin login
print("\n2. Testing admin login...")
session = requests.Session()
response = session.post(
    f'{BASE_URL}/api/admin/login',
    json={'email': 'admin@test.com', 'password': 'AdminPass123!'},
    headers={'Origin': FRONTEND_ORIGIN}
)

if response.status_code != 200:
    print(f"   ❌ Login failed: {response.text}")
    exit(1)

data = response.json()
token = data.get('token')
admin_id = data.get('admin_id')
admin_name = data.get('name')

if not token:
    print("   ❌ No token returned from login")
    exit(1)

print(f"   ✅ Login successful")
print(f"      Admin ID: {admin_id}")
print(f"      Admin Name: {admin_name}")
print(f"      Token: {token[:30]}...")

# Test 3: Test authentication with session cookie
print("\n3. Testing auth check with session cookie...")
response = session.get(
    f'{BASE_URL}/api/admin/check-auth',
    headers={'Origin': FRONTEND_ORIGIN}
)

if response.status_code != 200:
    print(f"   ❌ Auth check failed: {response.text}")
    exit(1)

data = response.json()
if not data.get('authenticated'):
    print("   ❌ Not authenticated")
    exit(1)

auth_method = data.get('auth_method', 'unknown')
print(f"   ✅ Authenticated with {auth_method} method")
print(f"      Admin ID: {data.get('admin_id')}")
print(f"      Admin Name: {data.get('name')}")

# Test 4: Test authentication with token (no session)
print("\n4. Testing auth check with token (without session cookie)...")
new_session = requests.Session()
headers = {
    'Origin': FRONTEND_ORIGIN,
    'Authorization': f'Bearer {token}'
}
response = new_session.get(
    f'{BASE_URL}/api/admin/check-auth',
    headers=headers
)

if response.status_code != 200:
    print(f"   ❌ Token auth failed: {response.text}")
    exit(1)

data = response.json()
if not data.get('authenticated'):
    print("   ❌ Token authentication failed")
    exit(1)

print(f"   ✅ Authenticated with {data.get('auth_method')} method")
print(f"      Admin ID: {data.get('admin_id')}")
print(f"      Admin Name: {data.get('name')}")

# Test 5: Test logout
print("\n5. Testing logout...")
response = session.post(
    f'{BASE_URL}/api/admin/logout',
    headers={'Origin': FRONTEND_ORIGIN}
)

if response.status_code != 200:
    print(f"   ❌ Logout failed: {response.text}")
    exit(1)

print(f"   ✅ Logout successful")

# Test 6: Verify auth fails after logout
print("\n6. Verifying auth fails after logout...")
response = session.get(
    f'{BASE_URL}/api/admin/check-auth',
    headers={'Origin': FRONTEND_ORIGIN}
)

if response.status_code == 401:
    data = response.json()
    if not data.get('authenticated'):
        print(f"   ✅ Auth correctly rejected after logout")
    else:
        print("   ❌ Still authenticated after logout")
        exit(1)
else:
    print(f"   ❌ Expected 401 status, got {response.status_code}")
    exit(1)

# Test 7: Web page accessibility
print("\n7. Testing web page accessibility...")
pages = [
    ('Admin Login', 'admin_login.html'),
    ('Admin Dashboard', 'admin_dashboard.html'),
    ('Test Token Login', 'test_admin_token_login.html'),
]

for name, page in pages:
    r = requests.get(f'{FRONTEND_URL}/{page}')
    if r.status_code == 200:
        print(f"   ✅ {name}: http://127.0.0.1:5500/{page}")
    else:
        print(f"   ❌ {name}: Could not access")

print("\n" + "="*70)
print(" ✅ ALL TESTS PASSED!")
print("="*70)

print("\n📋 QUICK START GUIDE\n")
print("1. Make sure both servers are running:")
print("   - Backend: python backend/app.py")
print("   - Frontend: python run_frontend.py\n")

print("2. Go to admin login page:")
print("   🔗 http://127.0.0.1:5500/admin_login.html\n")

print("3. Enter credentials:")
print("   📧 Email: admin@test.com")
print("   🔐 Password: AdminPass123!\n")

print("4. You should be redirected to the dashboard")
print("5. Enjoy the admin dashboard! 🎉\n")

print("="*70 + "\n")
