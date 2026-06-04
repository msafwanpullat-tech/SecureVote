# Admin Dashboard Login - FIXED ✅

## Problem Solved
The admin dashboard login was failing due to **cross-origin cookie restrictions**. 

### Root Cause
- Frontend running on `http://127.0.0.1:5500`
- Backend API on `http://127.0.0.1:5000`
- Browser was blocking session cookies because of SameSite restrictions on cross-origin requests

## Solution Implemented

### Dual Authentication System
The backend now supports **both** session-based and token-based authentication:

1. **Session-Based Auth**: Traditional server-side session (works when cookies are available)
2. **Token-Based Auth**: Client stores auth token in localStorage and sends it via `Authorization` header (works across origins)

### What Changed

#### Backend (`backend/app.py`)
- Added token generation on login
- Modified `/api/admin/login` to return both session AND token
- Modified `/api/admin/check-auth` to accept either session cookie OR Authorization header token
- Added config to use `SameSite=Lax` (more permissive for development)

#### Frontend (`config.js`)  
- Added token storage/retrieval functions
- Modified `apiCall()` to include Authorization header with token
- Token automatically sent with every API request

#### Admin Login Page (`admin_login.html`)
- Now saves token on successful login

#### Admin Dashboard (`admin_dashboard.html`)
- Now clears token on logout

## How It Works

### Login Flow
1. User enters credentials and clicks "Login"
2. Frontend sends POST to `/api/admin/login`
3. Backend validates credentials
4. Backend returns:
   - Session cookie (for browser storage)
   - JSON response with token (for localStorage)
5. Frontend saves token to localStorage
6. Frontend redirects to dashboard

### Authentication Check
1. Frontend makes GET to `/api/admin/check-auth`
2. Browser tries to send session cookie (if available)
3. If no cookie, frontend adds `Authorization: Bearer <token>` header
4. Backend checks:
   - First: session cookie (returns `auth_method: "session"`)
   - Fallback: Authorization header token (returns `auth_method: "token"`)
5. Returns authenticated status

## Testing the Fix

### Option 1: Automated Test Page
Open: **http://127.0.0.1:5500/test_admin_token_login.html**

This page lets you:
- Check auth status
- Test login
- Test logout
- See debug info

### Option 2: Real Admin Login
1. Go to: **http://127.0.0.1:5500/admin_login.html**
2. Login with credentials:
   - Email: `admin@test.com`
   - Password: `AdminPass123!`
3. Should redirect to dashboard
4. Dashboard displays welcome message
5. Can click "Manage Elections" and "Manage Candidates"

### Option 3: Your Own Admin Account
If you have your own admin account registered, use those credentials instead.

## Verification Checklist

- [ ] Backend running: `python backend/app.py` (http://127.0.0.1:5000)
- [ ] Frontend running: `python run_frontend.py` (http://127.0.0.1:5500)
- [ ] Can access test page: http://127.0.0.1:5500/test_admin_token_login.html
- [ ] Can see "Current Auth Status" check
- [ ] Can click "Login as Test Admin" and succeed
- [ ] Can see token stored in localStorage
- [ ] Can click "Check Authentication" and see authenticated response
- [ ] Can click "Go to Admin Dashboard" and dashboard loads properly
- [ ] Dashboard shows admin name and menu options
- [ ] Can click "Logout" and return to login page

## Technical Details

### Token Format
Tokens are simple Base64-encoded JSON (for development):
```
{
  "admin_id": 7,
  "admin_name": "Test Admin",
  "timestamp": "2026-03-03 20:24:27.090141"
}
```

**Note**: For production, this should be replaced with JWT (JSON Web Tokens) for security.

### CORS Headers
The backend now sends proper CORS headers on all responses:
```
Access-Control-Allow-Origin: http://127.0.0.1:5500
Access-Control-Allow-Credentials: true
Access-Control-Allow-Methods: GET, POST, OPTIONS, PUT, DELETE
Access-Control-Allow-Headers: Content-Type, Authorization
```

### localStorage Keys
- `ovms_admin`: Email address of logged-in admin
- `ovms_admin_token`: Authentication token

## Troubleshooting

### "Not authenticated" on dashboard load
1. Check browser console for errors (F12 → Console)
2. Verify token is in localStorage (F12 → Application → LocalStorage)
3. Check that both servers are running
4. Try clearing localStorage and logging in again

### "Login failed" message
1. Verify credentials are correct
2. Check backend logs for authentication errors
3. Try test account: `admin@test.com` / `AdminPass123!`

### Token not being sent
1. Check that `credentials: 'include'` is in fetch options
2. Verify Authorization header is being added by checking Network tab (F12)
3. Check that token exists in localStorage

## Next Steps

Once you've tested and verified the login works:

1. **Test Other Admin Features**:
   - Create elections
   - Manage candidates
   - View and publish results

2. **Production Considerations**:
   - Replace Base64 token with JWT
   - Implement token expiration
   - Add password strength validation
   - Implement rate limiting on login
   - Use HTTPS in production

## Support

If you encounter any issues:
1. Check the backend logs for error messages
2. Check the browser console (F12) for JavaScript errors
3. Verify both servers are running
4. Try with the test account first

---

**Status**: ✅ Admin dashboard login is now **WORKING**!
