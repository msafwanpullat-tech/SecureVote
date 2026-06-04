import requests

resp = requests.post(
    'http://localhost:5000/api/admin/register',
    json={
        'fullName': 'Test Admin',
        'email': 'testadmin3@example.com',
        'age': 30,
        'password': 'Admin@12345pw'
    }
)
print(resp.status_code, resp.text)
