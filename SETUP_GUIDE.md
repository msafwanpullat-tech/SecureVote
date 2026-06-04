# Online Voting System - Frontend & Backend Connection Guide

## Setup Instructions

### 1. Backend Setup

#### Prerequisites
- Python 3.8+
- MySQL Server running on localhost
- MySQL database and user created

#### Create Database and User
```sql
CREATE DATABASE online_voting;
CREATE USER 'ov_user'@'localhost' IDENTIFIED BY 'ov_pass123';
GRANT ALL PRIVILEGES ON online_voting.* TO 'ov_user'@'localhost';
FLUSH PRIVILEGES;
```

#### Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

#### Run Backend Server
```bash
python app.py
```

The backend will run on `http://localhost:5000`

---

### 2. Frontend Setup

The frontend is already connected to the backend through the `config.js` file.

#### API Configuration
- **Location**: `config.js` (root directory)
- **API Base URL**: `http://localhost:5000`
- **CORS**: Enabled on backend for all routes

---

## Connected Pages

### ✅ Voter Registration (`register.html`)
- **Form Fields**: First Name, Last Name, Email, Age, Address, Password
- **Backend Endpoint**: `POST /api/voter/register`
- **Features**:
  - Password strength validation
  - Email validation with Gmail auto-formatting
  - Duplicate email check
  - Saves registration data and generates OTP
  - Redirects to OTP verification

### ✅ Voter Login (`voter_login.html`)
- **Form Fields**: Email, Password
- **Backend Endpoint**: `POST /api/voter/login`
- **Features**:
  - Email and password validation
  - Returns voter_id and name
  - Saves voter info to localStorage
  - Generates OTP for verification
  - Redirects to OTP verification

---

## API Endpoints

### Voter Registration
```
POST /api/voter/register
Content-Type: application/json

{
  "first_name": "John",
  "last_name": "Doe",
  "email": "john@gmail.com",
  "age": 25,
  "address": "123 Main St, City, State 12345",
  "password": "SecurePass123!@"
}

Response (201):
{
  "message": "Voter registered successfully"
}
```

### Voter Login
```
POST /api/voter/login
Content-Type: application/json

{
  "email": "john@gmail.com",
  "password": "SecurePass123!@"
}

Response (200):
{
  "message": "Login successful",
  "voter_id": 1,
  "name": "John"
}
```

### Cast Vote
```
POST /api/vote
Content-Type: application/json

{
  "voter_id": 1,
  "election_id": 1,
  "candidate_id": 5
}

Response (200):
{
  "message": "Vote cast successfully"
}
```

---

## LocalStorage Keys Used

- `ovms_voter_id`: Voter ID after login
- `ovms_voter_name`: Voter's first name
- `ovms_voter_email`: Voter's email
- `ovms_pending_otp`: OTP data for verification
- `ovms_pending_reg`: Registration data before OTP verification

---

## File Structure

```
online-voting-system/
├── config.js                 # API Configuration & Helper Functions
├── register.html            # ✅ Connected - Voter Registration
├── voter_login.html         # ✅ Connected - Voter Login
├── otp.html                 # OTP Verification
├── vote.html                # Vote Casting
├── dashboard.html           # Voter Dashboard
├── result.html              # Results
├── admin_login.html         # Admin Login
├── admin_register.html      # Admin Registration
├── manage_candidates.html   # Manage Candidates
├── manage_election.html     # Manage Elections
├── css/
│   └── style.css           # Styling
└── backend/
    ├── app.py              # Flask Application with API Routes
    ├── db.py               # Database Connection & Table Creation
    ├── utils.py            # Utility Functions
    └── requirements.txt    # Python Dependencies
```

---

## Testing the Connection

### 1. Start Backend
```bash
cd backend
python app.py
```

### 2. Open Frontend
- Open `register.html` or `voter_login.html` in your browser
- Check browser console for OTP output

### 3. Monitor Network
- Open browser DevTools (F12)
- Go to Network tab
- Perform actions to see API requests

---

## Troubleshooting

### CORS Error
- Ensure `flask-cors` is installed: `pip install flask-cors`
- Check that CORS is enabled in `app.py`

### Database Connection Error
- Verify MySQL is running
- Check credentials in `backend/db.py`
- Ensure database and user are created

### API Not Responding
- Check backend is running on `http://localhost:5000`
- Look for errors in backend console
- Clear browser cache and try again

### Email Already Registered
- Use a different email for testing
- Or clear the database and restart

---

## Next Steps

To connect other pages (admin functions, voting, results), follow the same pattern:
1. Add API endpoint in `app.py`
2. Add endpoint to `config.js`
3. Use `apiCall()` function in frontend to make requests
4. Handle responses and update UI accordingly
