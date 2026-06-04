# Frontend-Backend Connection Summary

## What Was Done ✅

### 1. **Backend Configuration**
   - ✅ Added CORS support to `app.py` (enabled for all routes)
   - ✅ Created `requirements.txt` with all dependencies
   - **Key Change**: Imported and initialized `flask-cors` to allow frontend requests

### 2. **Frontend API Configuration**
   - ✅ Created `config.js` with centralized API configuration
   - **Contains**:
     - API base URL: `http://localhost:5000`
     - All API endpoints
     - Reusable `apiCall()` function for making requests

### 3. **Connected Pages**
   
   #### Register Page (`register.html`)
   - ✅ Added script link to `config.js`
   - ✅ Replaced form submission with `registerVoter()` function
   - ✅ Now calls backend `/api/voter/register` endpoint
   - ✅ Handles success/error responses
   - ✅ Saves voter data to localStorage on success
   
   #### Login Page (`voter_login.html`)
   - ✅ Added script link to `config.js`
   - ✅ Replaced form submission with `loginVoter()` function
   - ✅ Now calls backend `/api/voter/login` endpoint
   - ✅ Handles success/error responses
   - ✅ Saves voter session data to localStorage
   - ✅ Generates OTP for verification

---

## How to Run

### Step 1: Install Backend Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### Step 2: Setup MySQL Database
```sql
CREATE DATABASE online_voting;
CREATE USER 'ov_user'@'localhost' IDENTIFIED BY 'ov_pass123';
GRANT ALL PRIVILEGES ON online_voting.* TO 'ov_user'@'localhost';
FLUSH PRIVILEGES;
```

### Step 3: Start Backend Server
```bash
cd backend
python app.py
```
✅ Backend will run on `http://localhost:5000`

### Step 4: Open Frontend in Browser
- Open `register.html` or `voter_login.html`
- Forms now send data to backend
- Responses show in error messages on page

---

## Files Modified/Created

| File | Change | Status |
|------|--------|--------|
| `backend/app.py` | Added CORS import and initialization | ✅ |
| `backend/requirements.txt` | Created with dependencies | ✅ |
| `register.html` | Added config.js script, updated form handling | ✅ |
| `voter_login.html` | Added config.js script, updated form handling | ✅ |
| `config.js` | **CREATED** - Centralized API config | ✅ |
| `SETUP_GUIDE.md` | **CREATED** - Detailed setup guide | ✅ |

---

## API Calls Made

### Registration Flow
1. User fills registration form
2. Frontend calls: `POST /api/voter/register`
3. Backend validates and stores in database
4. Frontend generates OTP and redirects to OTP page

### Login Flow
1. User enters email and password
2. Frontend calls: `POST /api/voter/login`
3. Backend validates credentials
4. Frontend stores voter_id and name in localStorage
5. Frontend generates OTP and redirects to OTP page

---

## Testing

Open browser **Developer Tools (F12)** → **Console** to see:
- OTP for testing (e.g., `Demo OTP for user@gmail.com: 123456`)
- API responses
- Any errors

In **Network** tab, you can see:
- API requests to `http://localhost:5000`
- Request/response payloads
- Status codes

---

## What Still Needs Connection

To fully connect the remaining pages, follow the same pattern:
- `otp.html` - OTP verification endpoint
- `vote.html` - Cast vote with `/api/vote` endpoint
- `dashboard.html` - Get user data
- `result.html` - Get election results
- `admin_login.html` - Admin authentication
- `manage_candidates.html` - CRUD candidates
- `manage_election.html` - CRUD elections

---

## Key Functions in `config.js`

### `apiCall(endpoint, method, data)`
- Universal function for all API calls
- Handles headers, method, body
- Returns `{success, status, data/error}`
- Usage: `await apiCall(API_ENDPOINTS.VOTER_LOGIN, 'POST', {...})`

---

**Status: Frontend ↔ Backend Connection Ready!** ✅
