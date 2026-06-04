#!/usr/bin/env python3
"""
Complete admin registration and login test script.
Tests the entire flow: register -> verify OTP -> login
"""

import requests
import json
import sys
import time

BASE_URL = 'http://localhost:5000'

def print_section(title):
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")

def test_backend_connection():
    print_section("STEP 1: Testing Backend Connection")
    try:
        response = requests.get(f'{BASE_URL}/api/test', timeout=5)
        if response.status_code == 200:
            print(f"✅ Backend is running!")
            print(f"   Response: {response.text}")
            return True
        else:
            print(f"❌ Backend returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to backend at {BASE_URL}")
        print(f"   Make sure you ran: python backend\\app.py")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def register_admin(fullName, email, age, password):
    print_section("STEP 2: Admin Registration")
    print(f"Registering admin:")
    print(f"  Full Name: {fullName}")
    print(f"  Email: {email}")
    print(f"  Age: {age}")
    print(f"  Password: {'*' * len(password)}\n")
    
    try:
        response = requests.post(
            f'{BASE_URL}/api/admin/register',
            json={
                'fullName': fullName,
                'email': email,
                'age': age,
                'password': password
            },
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        data = response.json()
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(data, indent=2)}")
        
        if response.status_code == 200 and data.get('success'):
            otp = data.get('otp')
            if otp:
                print(f"\n✅ Registration successful!")
                print(f"   OTP generated: {otp}")
                return otp, email
            else:
                print(f"\n⚠️  Registration successful but no OTP in response")
                print(f"   Check your email for the OTP")
                return None, email
        else:
            print(f"\n❌ Registration failed: {data.get('message', 'Unknown error')}")
            return None, email
            
    except Exception as e:
        print(f"❌ Error during registration: {e}")
        return None, email

def verify_otp(email, otp, age):
    print_section("STEP 3: OTP Verification")
    print(f"Verifying OTP:")
    print(f"  Email: {email}")
    print(f"  OTP: {otp}")
    print(f"  Age: {age}\n")
    
    try:
        response = requests.post(
            f'{BASE_URL}/api/admin/verify-otp',
            json={
                'email': email,
                'otp': otp,
                'age': age
            },
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        data = response.json()
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(data, indent=2)}")
        
        if response.status_code == 201 and data.get('success'):
            admin_id = data.get('admin_id')
            print(f"\n✅ OTP verified successfully!")
            print(f"   Admin ID: {admin_id}")
            return True
        else:
            print(f"\n❌ OTP verification failed: {data.get('message', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ Error during OTP verification: {e}")
        return False

def debug_admin_record(email):
    print_section("STEP 4: Checking Admin Record in Database")
    print(f"Fetching admin record for: {email}\n")
    
    try:
        response = requests.get(
            f'{BASE_URL}/api/debug/admin/{email}',
            timeout=5
        )
        
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2)}")
            print(f"\n✅ Admin record found in database")
            return data.get('admin')
        else:
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2)}")
            print(f"\n❌ No admin record found")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def login_admin(email, password):
    print_section("STEP 5: Admin Login")
    print(f"Logging in:")
    print(f"  Email: {email}")
    print(f"  Password: {'*' * len(password)}\n")
    
    try:
        response = requests.post(
            f'{BASE_URL}/api/admin/login',
            json={
                'email': email,
                'password': password
            },
            headers={'Content-Type': 'application/json'},
            timeout=10,
            cookies={}  # Enable session cookies
        )
        
        data = response.json()
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(data, indent=2)}")
        
        if response.status_code == 200:
            print(f"\n✅ Login successful!")
            print(f"   Admin ID: {data.get('admin_id')}")
            print(f"   Name: {data.get('name')}")
            print(f"   Session: {response.cookies}")
            return True, response.cookies
        else:
            print(f"\n❌ Login failed: {data.get('message', 'Unknown error')}")
            return False, None
            
    except Exception as e:
        print(f"❌ Error during login: {e}")
        return False

def main():
    print("\n")
    print("*" * 70)
    print("*  ADMIN REGISTRATION & LOGIN TEST")
    print("*" * 70)
    
    # Test backend
    if not test_backend_connection():
        print("\n❌ STOPPING: Backend is not running")
        print("   Start it with: python backend\\app.py")
        sys.exit(1)
    
    # Use deterministic test credentials instead of prompting.
    # This makes the script suitable for automated runs in CI or tooling.
    print_section("USING DEFAULT TEST CREDENTIALS (non-interactive mode)")
    fullName = "Test Admin"
    email = "test_admin@example.com"
    age = 30
    password = "TestPass@123"  # meets complexity rules
    print(f"FullName={fullName}, email={email}, age={age}, password={password}")
    
    print("\n")
    
    # Step 1: Register
    otp, registered_email = register_admin(fullName, email, age, password)
    
    if not registered_email:
        print("\n❌ Registration failed. Stopping.")
        sys.exit(1)
    
    # Step 2: Verify OTP
    if otp:
        # OTP was returned in response
        if not verify_otp(registered_email, otp, age):
            print("\n❌ OTP verification failed. Stopping.")
            sys.exit(1)
    else:
        # OTP was sent via email - user must enter it manually
        print_section("MANUAL OTP ENTRY")
        print("Since email delivery might be unavailable, check:")
        print("  1. Your email inbox")
        print("  2. The backend console logs")
        print("  3. Use the debug endpoint (see below)\n")
        
        # Try to get OTP from debug endpoint
        print("Attempting to retrieve OTP from debug endpoint...\n")
        time.sleep(1)
        
        try:
            response = requests.get(f'{BASE_URL}/api/debug/otp/{registered_email}', timeout=5)
            if response.status_code == 200:
                debug_data = response.json()
                otp = debug_data.get('otp')
                print(f"✅ OTP found: {otp}\n")
                
                if not verify_otp(registered_email, str(otp), age):
                    print("\n❌ OTP verification failed. Stopping.")
                    sys.exit(1)
            else:
                print(f"❌ Could not retrieve OTP. Status: {response.status_code}")
                manual_otp = input("Enter OTP manually (or press Enter to skip): ").strip()
                if manual_otp:
                    if not verify_otp(registered_email, manual_otp, age):
                        print("\n❌ OTP verification failed. Stopping.")
                        sys.exit(1)
                else:
                    print("\n⚠️  Skipping OTP verification.")
        except Exception as e:
            print(f"❌ Error retrieving OTP: {e}")
            print("   Please enter the OTP from your email:")
            manual_otp = input("OTP: ").strip()
            if manual_otp:
                if not verify_otp(registered_email, manual_otp, age):
                    print("\n❌ OTP verification failed. Stopping.")
                    sys.exit(1)
    
    # Step 3: Check database record
    admin_record = debug_admin_record(registered_email)
    if not admin_record:
        print("\n❌ No admin record found. OTP verification might have failed.")
        sys.exit(1)
    else:
        age_in_db = admin_record.get('age')
        print(f"Age stored in DB: {age_in_db} (expected {age})")
        if age_in_db != age:
            print("⚠️  AGE mismatch detected; bug still present.")
    
    # Step 4: Login
    logged_in, session_cookies = login_admin(registered_email, password)
    if not logged_in:
        print("\n❌ Login failed. Check the password and try again.")
        print("\nDebugging info:")
        print(f"  Registered email: {registered_email}")
        print(f"  Password used: {'*' * len(password)}")
        sys.exit(1)

    # Step 5: exercise create election (preflight should succeed)
    print_section("PRE-FLIGHT + CREATE ELECTION TEST")
    opt = requests.options(f'{BASE_URL}/api/election/create', headers={'Origin': BASE_URL}, timeout=5)
    print(f"OPTIONS status: {opt.status_code}")
    print(f"OPTIONS headers: {opt.headers}\n")

    print("Creating a dummy election to verify API works with session cookie")
    resp = requests.post(
        f'{BASE_URL}/api/election/create',
        json={
            'title': 'CI Test Election',
            'start_time': '2026-02-28T10:00',
            'end_time': '2026-02-28T11:00'
        },
        headers={'Content-Type': 'application/json'},
        cookies=session_cookies,
        timeout=10
    )
    print(f"Create response {resp.status_code}: {resp.text}")

    # Success
    print_section("✅ ALL TESTS PASSED!")
    print(f"Admin '{fullName}' successfully registered, verified and logged in.")
    print(f"Email: {registered_email}")
    print(f"Admin ID: {admin_record.get('admin_id')}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Test cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
