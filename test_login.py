import urllib.request, json
url = 'http://localhost:5000/api/admin/login'
data = json.dumps({"email":"safvanp1230@gmail.com","password":"SAFVANp@12345"}).encode('utf-8')
req = urllib.request.Request(url, data=data, headers={'Content-Type':'application/json'})
try:
    with urllib.request.urlopen(req) as resp:
        print('Status:', resp.status)
        print('Headers:')
        for k,v in resp.getheaders():
            print(k+':', v)
        body = resp.read().decode('utf-8')
        print('Body:', body)
except urllib.error.HTTPError as e:
    print('HTTPError:', e.code)
    print('Headers:')
    for k,v in e.headers.items():
        print(k+':', v)
    print('Body:', e.read().decode('utf-8'))
except Exception as e:
    print('Error:', e)
