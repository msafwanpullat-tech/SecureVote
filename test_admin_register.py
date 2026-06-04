import requests
import json

# Test admin registration
url = "http://localhost:5000/api/admin/register"
payload = {
    "fullName": "Test Admin",
    "email": "testadmin123@gmail.com",
    "age": 25,
    "password": "TestPass123@"
}

headers = {
    "Content-Type": "application/json"
}

print("Sending admin registration request...")
print(f"URL: {url}")
print(f"Payload: {json.dumps(payload, indent=2)}")

try:
    response = requests.post(url, json=payload, headers=headers)
    print(f"\nResponse Status: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"Response Body: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"Error: {str(e)}")
    import traceback
    traceback.print_exc()
