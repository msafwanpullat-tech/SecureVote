#!/usr/bin/env python3
"""Test the full admin login and check-auth flow with session cookies"""
import requests
import json

BASE_URL = 'http://127.0.0.1:5000'

# Create a session to maintain cookies
session = requests.Session()

print("=" * 70)
print("TEST: Admin Login and Session Persistence")
print("=" * 70)

# Step 1: Login
print("\n1. Logging in as admin...")
login_response = session.post(
    f'{BASE_URL}/api/admin/login',
    json={'email': 'admin@test.com', 'password': 'AdminPass123!'},
    headers={'Content-Type': 'application/json'}
)

print(f"   Status: {login_response.status_code}")
print(f"   Response: {login_response.json()}")
print(f"   Cookies: {dict(session.cookies)}")

# Step 2: Check auth
print("\n2. Checking admin auth (with session cookie)...")
check_response = session.get(
    f'{BASE_URL}/api/admin/check-auth',
    headers={'Content-Type': 'application/json'}
)

print(f"   Status: {check_response.status_code}")
print(f"   Response: {check_response.json()}")

if check_response.status_code == 200:
    print("\n✅ SUCCESS: Session is properly maintained!")
else:
    print("\n❌ FAILED: Session cookie is not being maintained!")
