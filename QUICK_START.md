# Quick Start Guide - Frontend & Backend Connection

## 🚀 Get Started in 5 Minutes

### 1. Install Backend Dependencies (1 minute)
```bash
cd backend
pip install -r requirements.txt
```

### 2. Create MySQL Database (1 minute)
Open MySQL CLI and run:
```sql
CREATE DATABASE online_voting;
CREATE USER 'ov_user'@'localhost' IDENTIFIED BY 'ov_pass123';
GRANT ALL PRIVILEGES ON online_voting.* TO 'ov_user'@'localhost';
FLUSH PRIVILEGES;
```

### 3. Start Backend (30 seconds)
```bash
cd backend
python app.py
```
✅ Backend running on `http://localhost:5000`

### 4. Open Frontend (30 seconds)
- Right-click on `register.html` or `voter_login.html`
- Select "Open with Browser"

### 5. Test It! (1 minute)
- Fill out the registration form
- Submit → Backend stores data
- Check browser console (F12) for OTP

---

## 📋 What's Working Now

✅ **Voter Registration** - `register.html`
- Submit form → Backend API
- Validation happens in backend
- Data saved to MySQL

✅ **Voter Login** - `voter_login.html`
- Submit credentials → Backend API
- Returns voter_id and name
- Saves session to localStorage

---

## 🔧 How It Works

### Architecture
```
[Browser] ←→ config.js ←→ Flask Backend ←→ MySQL
  ↓
HTML Form
  ↓
JavaScript Event Listener
  ↓
apiCall() function in config.js
  ↓
POST to http://localhost:5000/api/...
  ↓
Backend processes & returns JSON
  ↓
JavaScript handles response
```

### Key Files
- **`config.js`** - API URLs and helper function
- **`register.html`** - Registration page (connected)
- **`voter_login.html`** - Login page (connected)
- **`backend/app.py`** - API endpoints
- **`backend/db.py`** - Database connection

---

## 🎯 Test Scenarios

### Scenario 1: Register New Voter
1. Open `register.html`
2. Fill in:
   - First Name: `John`
   - Last Name: `Doe`
   - Email: `john@gmail.com`
   - Age: `25`
   - Address: `123 Main St`
   - Password: `SecurePass123!@`
   - Confirm: `SecurePass123!@`
3. Click "Register"
4. See success message → redirects to OTP page
5. ✅ Data saved to MySQL database

### Scenario 2: Duplicate Email (Error)
1. Register with same email again
2. See error: "Email already registered"
3. Try different email
4. ✅ Backend validation working

### Scenario 3: Login
1. Open `voter_login.html`
2. Enter registered email and password
3. Click "Login"
4. See success message → redirects to OTP page
5. ✅ Backend retrieves voter data

### Scenario 4: Wrong Password (Error)
1. Enter correct email, wrong password
2. See error: "Invalid credentials"
3. ✅ Backend validation working

---

## 🐛 Debugging

### Check Backend is Running
- Open `http://localhost:5000` in browser
- Should see: "Backend running successfully"
- If error: Run `python app.py` in backend folder

### View Network Requests
1. Open Developer Tools (F12)
2. Go to "Network" tab
3. Perform an action (register/login)
4. See requests to `http://localhost:5000/api/...`
5. Click request → see response in "Response" tab

### Check Database
```bash
# Connect to MySQL
mysql -u ov_user -p
# Password: ov_pass123

# View voters
USE online_voting;
SELECT * FROM voter;
```

### View Console Messages
1. Open Developer Tools (F12)
2. Go to "Console" tab
3. OTP displayed like: `Demo OTP for email@gmail.com: 123456`

---

## 📝 Checklist

- [ ] Python installed (3.8+)
- [ ] MySQL installed and running
- [ ] Backend dependencies installed (`pip install -r requirements.txt`)
- [ ] Database created with correct user
- [ ] Backend server running (`python app.py`)
- [ ] Can access `http://localhost:5000`
- [ ] Browser can open HTML files
- [ ] No firewall blocking localhost:5000

---

## 🆘 Common Issues

| Issue | Solution |
|-------|----------|
| "Connection refused" | Backend not running. Run `python app.py` |
| "CORS error" | `flask-cors` not installed. Run `pip install flask-cors` |
| "Database connection error" | Check MySQL credentials in `backend/db.py` |
| "Module not found" | Install dependencies: `pip install -r requirements.txt` |
| "Email already exists" | Use different email or clear database |

---

## 📚 Learn More

- **SETUP_GUIDE.md** - Detailed setup instructions
- **CONNECTION_SUMMARY.md** - Technical overview
- **API_USAGE_EXAMPLES.js** - Code examples for other pages

---

## 🎓 Next Steps

Once basic connection works:

1. **Connect more pages** using same `apiCall()` pattern
2. **Add more backend endpoints** (elections, candidates, results)
3. **Add authentication tokens** (JWT) for security
4. **Deploy to cloud** (Azure, AWS, Heroku)

---

**You're all set! 🎉 Start with register.html and test the connection.**
