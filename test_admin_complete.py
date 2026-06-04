#!/usr/bin/env python3
"""
Complete test of admin registration flow
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_admin_registration():
    print("\n" + "="*60)
    print("TESTING ADMIN REGISTRATION FLOW")
    print("="*60)
    
    # Test data
    test_email = f"testadmin{int(time.time())}@gmail.com"  # Unique email each time
    test_payload = {
        "fullName": "Test Admin User",
        "email": test_email,
        "age": 25,
        "password": "SecurePass123@"
    }
    
    print(f"\nTest Email: {test_email}")
    print(f"Password: {test_payload['password']}")
    
    # Step 1: Register admin
    print("\n" + "-"*60)
    print("STEP 1: Admin Registration")
    print("-"*60)
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/admin/register",
            json=test_payload,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2)}")
        
        if not response.ok:
            print("❌ Registration failed!")
            return False
        
        if not result.get('success'):
            print("❌ Registration returned success=false!")
            return False
        
        otp = result.get('otp')
        if not otp:
            print("⚠️  No OTP in response (might be disabled in production)")
            print("In production, check email for OTP")
            return True
        
        print(f"✅ Registration successful! OTP: {otp}")
        
    except Exception as e:
        print(f"❌ Registration request failed: {e}")
        return False
    
    # Step 2: Verify OTP (only if we have it)
    if otp:
        print("\n" + "-"*60)
        print("STEP 2: OTP Verification")
        print("-"*60)
        
        verify_payload = {
            "email": test_email,
            "otp": otp,
            "age": test_payload['age']
        }
        
        try:
            response = requests.post(
                f"{BASE_URL}/api/admin/verify-otp",
                json=verify_payload,
                headers={"Content-Type": "application/json"}
            )
            
            print(f"Status Code: {response.status_code}")
            result = response.json()
            print(f"Response: {json.dumps(result, indent=2)}")
            
            if response.status_code == 201:
                print("✅ OTP verification successful! Admin registered.")
                return True
            else:
                print("❌ OTP verification failed!")
                return False
                
        except Exception as e:
            print(f"❌ OTP verification request failed: {e}")
            return False
    
    return True

if __name__ == "__main__":
    success = test_admin_registration()
    
    print("\n" + "="*60)
    if success:
        print("✅ ADMIN REGISTRATION TEST PASSED")
    else:
        print("❌ ADMIN REGISTRATION TEST FAILED")
    print("="*60 + "\n")
