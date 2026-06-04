# SecureVote - Online Voting System
## Complete System Setup & Testing Guide

### Current Status: ✅ REGISTRATION WORKING

---

## System Architecture

```
┌─────────────────────────────────────────────┐
│         SECUREVOTE VOTING SYSTEM             │
├─────────────────────────────────────────────┤
│                                              │
│  FRONTEND (Port 5500)                        │
│  ├── index.html (Landing)                    │
│  ├── register.html (Voter Registration)      │
│  ├── otp.html (OTP Verification)             │
│  ├── voter_login.html (Voter Login)          │
│  ├── vote.html (Vote Casting)                │
│  ├── dashboard.html (Results)                │
│  └── test_registration.html (API Testing)    │
│                                              │
│  ↕ (HTTP/CORS)                               │
│                                              │
│  BACKEND (Port 5000)                         │
│  ├── POST /api/voter/register                │
│  ├── POST /api/voter/verify-otp              │
│  ├── POST /api/voter/login                   │
│  ├── GET /api/elections                      │
│  ├── POST /api/vote                          │
│  └── GET /api/results                        │
│                                              │
│  ↕ (MySQL Connector)                         │
│                                              │
│  DATABASE (MySQL)                            │
│  ├── voter (email UNIQUE, password)          │
│  ├── election (id, title, status)            │
│  ├── candidate (id, election_id, name)       │
│  └── vote (id, voter_id, candidate_id)       │
│                                              │
└─────────────────────────────────────────────┘
```

---

## How to Run the System

### Terminal 1: Start Backend Server
```bash
cd c:\safvan\online-voting-system\backend
python app.py
# Server runs on http://127.0.0.1:5000
```

### Terminal 2: Start Frontend Server
```bash
cd c:\safvan\online-voting-system
python server.py
# Server runs on http://127.0.0.1:5500
```

### Browser: Access the System
- **Landing Page**: http://127.0.0.1:5500/index.html
- **Test Registration**: http://127.0.0.1:5500/test_registration.html
- **Voter Registration**: http://127.0.0.1:5500/register.html
- **Voter Login**: http://127.0.0.1:5500/voter_login.html
- **Voting**: http://127.0.0.1:5500/vote.html
- **Results**: http://127.0.0.1:5500/result.html

---

## Testing Workflow

### Step 1: Test Registration
1. Open http://127.0.0.1:5500/test_registration.html
2. Click "Test Backend" → Should see success
3. Enter email: test.abc@gmail.com
4. Click "Test Registration" → Should see success
5. **Check Backend Terminal** - You'll see the OTP generated (6 digits)
6. Copy the OTP code

### Step 2: Test OTP Verification
1. In the same test page, scroll to "Test 3: OTP Verification"
2. Email: test.abc@gmail.com (same as above)
3. OTP: [paste the 6 digits from backend terminal]
4. Click "Verify OTP" → Should see success

### Step 3: Test Voter Login
1. Scroll to "Test 4: Voter Login"
2. Email: test.abc@gmail.com
3. Password: Password123!@ (used in registration test)
4. Click "Test Login" → Should see success with voter_id

### Step 4: Use Full Registration Form
1. Go to http://127.0.0.1:5500/register.html
2. Fill form with:
   - First Name: John
   - Last Name: Doe
   - Email: john.test@gmail.com
   - Age: 25
   - Address: 123 Main St
   - Password: SecurePass123!@
   - Confirm Password: SecurePass123!@
3. Click Review then Register
4. Wait for OTP email (in test page, OTP prints to backend terminal)
5. Go to otp.html, paste OTP, verify

---

## API Endpoints Summary

### Voter Authentication
| Method | Endpoint | Body | Response |
|--------|----------|------|----------|
| POST | /api/voter/register | {first_name, last_name, email, age, address, password} | {message, email} |
| POST | /api/voter/verify-otp | {email, otp} | {message, voter_id} |
| POST | /api/voter/login | {email, password} | {message, voter_id} |

### Election Management
| Method | Endpoint | Response |
|--------|----------|----------|
| GET | /api/elections | [{election_id, title, status}] |
| GET | /api/election/{id}/candidates | [{candidate_id, name}] |

### Voting
| Method | Endpoint | Body | Response |
|--------|----------|------|----------|
| POST | /api/vote | {election_id, candidate_id} | {message} |
| GET | /api/election/{id}/results | - | {results with vote counts} |

---

## Database Schema

### voter table
```sql
CREATE TABLE voter (
    voter_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    email VARCHAR(100) UNIQUE,
    age INT,
    address TEXT,
    password VARCHAR(255)
);
```

### election table
```sql
CREATE TABLE election (
    election_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100),
    status VARCHAR(20),
    start_time DATETIME,
    end_time DATETIME,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### candidate table
```sql
CREATE TABLE candidate (
    candidate_id INT AUTO_INCREMENT PRIMARY KEY,
    election_id INT,
    name VARCHAR(100),
    description TEXT,
    FOREIGN KEY (election_id) REFERENCES election(election_id)
);
```

### vote table
```sql
CREATE TABLE vote (
    vote_id INT AUTO_INCREMENT PRIMARY KEY,
    voter_id INT,
    election_id INT,
    candidate_id INT,
    vote_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_voter_election (voter_id, election_id),
    FOREIGN KEY (voter_id) REFERENCES voter(voter_id),
    FOREIGN KEY (election_id) REFERENCES election(election_id),
    FOREIGN KEY (candidate_id) REFERENCES candidate(candidate_id)
);
```

---

## Key Features Implemented

✅ **Voter Registration**
- Form validation (name, email, age, address, password)
- Email UNIQUE constraint
- Password hashing with SHA256

✅ **Email OTP Verification**
- 6-digit OTP generation
- 10-minute expiry
- Gmail SMTP integration (configured)

✅ **Voter Authentication**
- Login with email & password
- Session-based auth
- Automatic voter_id assignment

✅ **One Vote Per Voter**
- UNIQUE constraint: (voter_id, election_id)
- Prevents duplicate voting

✅ **Vote Casting**
- Select election → select candidate → cast vote
- Real-time vote counting

✅ **Results Calculation**
- Vote count per candidate
- Vote percentage calculation
- Results aggregation by election

---

## Troubleshooting

### Issue: "Registration failed"
- **Check**: Is backend running on port 5000?
- **Check**: Are you using http:// (not file://)?
- **Check**: Does browser console show CORS errors? (F12)
- **Solution**: Restart backend and try again

### Issue: "OTP not received"
- **Check**: Backend terminal should show OTP printed
- **Note**: Emails not actually sent yet (Gmail config pending)
- **For testing**: Copy OTP from backend terminal

### Issue: "Email already registered"
- **Solution**: Use a different email address or delete the record from database

### Issue: "Backend not running"
- **Solution**: Run `cd c:\safvan\online-voting-system\backend && python app.py`
- **Verify**: http://127.0.0.1:5000/api/test should return a response

---

## Next Steps

1. ✅ Complete voter registration workflow
2. ✅ Test OTP verification
3. ✅ Test voter login
4. ⏳ **Create elections (admin panel)**
5. ⏳ **Add candidates to elections**
6. ⏳ **Test vote casting**
7. ⏳ **Verify results calculation**
8. ⏳ **Polish UI/UX**
9. ⏳ **Configure Gmail for real email sending**

---

## Configuration

### Backend Email (app.py)
```python
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'pullatsafvan641@gmail.com'
app.config['MAIL_PASSWORD'] = 'cnks bjsh ratv jgyc'  # Gmail App Password
```

### Database Connection (db.py)
```python
host="localhost"
user="ov_user"
password="ov_pass123"
database="online_voting"
```

---

## Team
Built with Flask, MySQL, and Vanilla JavaScript
