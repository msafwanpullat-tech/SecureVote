#!/usr/bin/env python3
"""Full admin login flow test"""
import requests
import json

BASE_URL = "http://localhost:5000"

# First, register a new admin with known credentials
test_email = "logintest@example.com"
test_password = "LoginTest123@"
test_fullname = "Login Tester"

print("=" * 60)
print("STEP 1: Register Admin")
print("=" * 60)

register_payload = {
    "fullName": test_fullname,
    "email": test_email,
    "age": 30,
    "password": test_password
}

try:
    resp = requests.post(
        f"{BASE_URL}/api/admin/register",
        json=register_payload,
        headers={"Content-Type": "application/json"},
        timeout=10
    )
    print(f"Status: {resp.status_code}")
    data = resp.json()
    print(f"Response: {json.dumps(data, indent=2)}")
    
    if resp.status_code != 200:
        print("❌ Registration failed!")
        exit(1)
    
    otp = data.get('otp')
    if not otp:
        print("⚠️  No OTP returned. Check your email.")
        otp = input("Enter OTP: ")
    print(f"OTP: {otp}\n")
    
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

# Verify OTP
print("=" * 60)
print("STEP 2: Verify OTP")
print("=" * 60)

verify_payload = {
    "email": test_email,
    "otp": otp,
    "age": 30
}

try:
    resp = requests.post(
        f"{BASE_URL}/api/admin/verify-otp",
        json=verify_payload,
        headers={"Content-Type": "application/json"},
        timeout=10
    )
    print(f"Status: {resp.status_code}")
    data = resp.json()
    print(f"Response: {json.dumps(data, indent=2)}\n")
    
    if resp.status_code != 201:
        print("❌ OTP verification failed!")
        exit(1)
    
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

# Now test login
print("=" * 60)
print("STEP 3: Admin Login")
print("=" * 60)

session_cookies = requests.Session()

login_payload = {
    "email": test_email,
    "password": test_password
}

try:
    resp = session_cookies.post(
        f"{BASE_URL}/api/admin/login",
        json=login_payload,
        headers={"Content-Type": "application/json"},
        timeout=10
    )
    print(f"Status: {resp.status_code}")
    data = resp.json()
    print(f"Response: {json.dumps(data, indent=2)}")
    print(f"Cookies: {dict(session_cookies.cookies)}\n")
    
    if resp.status_code != 200:
        print("❌ Login failed!")
        exit(1)
    
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

# Test check-auth with session
print("=" * 60)
print("STEP 4: Check Auth (with session cookie)")
print("=" * 60)

try:
    resp = session_cookies.get(
        f"{BASE_URL}/api/admin/check-auth",
        timeout=10
    )
    print(f"Status: {resp.status_code}")
    data = resp.json()
    print(f"Response: {json.dumps(data, indent=2)}")
    
    if data.get('authenticated'):
        print("\n✅ AUTHENTICATION SUCCESSFUL!")
        print(f"Admin ID: {data.get('admin_id')}")
        print(f"Name: {data.get('name')}")
    else:
        print("\n❌ NOT AUTHENTICATED!")
        print("This is the issue - session is not persisting!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)
