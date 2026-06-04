# Admin Session Management - Fixed

> **New update:** Added global OPTIONS handler in `app.py` so API
> preflight requests no longer trigger 405 errors. This keeps form
> submissions (e.g. election creation) from failing when frontend is
> served from another origin.


## Problem Summary
After admin login, users couldn't access "Manage Candidates" and "Manage Elections" pages because:
1. Session cookies weren't being sent (files opened via file:// protocol don't support cookies)
2. Admin dashboard didn't validate session before showing the page
3. CORS configuration needed adjustment

## Solution Implemented

### 1. **Frontend HTTP Server** ✅
Created `run_frontend.py` to serve HTML files via HTTP instead of file:// protocol
- **Why?** Browsers won't send cookies with file:// protocol
- **How to use:**
  ```bash
  python run_frontend.py
  ```
  This starts a server on http://localhost:8000

### 2. **Admin Dashboard Validation** ✅
Updated `admin_dashboard.html` to:
- Check server session before showing dashboard
- Redirect to login if not authenticated
- Properly call logout endpoint on logout button

### 3. **Improved Session Check** ✅
Enhanced `isAdminLoggedIn()` in `config.js` with:
- Better error handling
- Debug logging for troubleshooting
- Safer property access

### 4. **CORS Configuration** ✅
Improved Flask CORS settings to properly handle credentials with file:// and HTTP origins

## How to Run

### Terminal 1 - Backend API Server:
```bash
cd c:\safvan\online-voting-system
python backend/app.py
```
- Runs on http://localhost:5000

### Terminal 2 - Frontend HTTP Server:
```bash
cd c:\safvan\online-voting-system
python run_frontend.py
```
- Runs on http://localhost:8000

### Access the Application:
Open in browser: **http://localhost:8000/index.html**

## Workflow

1. **Home Page** → http://localhost:8000/index.html
2. **Admin Login** → http://localhost:8000/admin_login.html
3. **Admin Dashboard** → http://localhost:8000/admin_dashboard.html
   - ✅ Now validates login session
4. **Manage Elections** → http://localhost:8000/manage_election.html
5. **Manage Candidates** → http://localhost:8000/manage_candidates.html

## Session Flow

```
1. Admin logs in with credentials
   ↓
2. Backend validates and creates session cookie
   ↓
3. Admin redirected to dashboard
   ↓
4. Dashboard validates session using isAdminLoggedIn()
   ↓
5. If valid: show dashboard
   If not: redirect to login
   ↓
6. All subsequent API calls include session cookie (credentials: 'include')
```

## Files Modified

- `admin_dashboard.html` - Added session validation
- `config.js` - Enhanced isAdminLoggedIn() function
- `backend/app.py` - Improved CORS configuration
- `run_frontend.py` - New HTTP server for frontend

## Troubleshooting

**Still seeing "Please log in" message?**
1. Make sure running on http://localhost:8000 (not file://)
2. Check browser console for error messages
3. Verify backend is running on http://localhost:5000
4. Try clearing browser cookies and logging in again

**Cookies not being sent?**
1. Ensure using HTTP (not file://) – run `python run_frontend.py` or serve the
   frontend from the same origin as the backend.
2. Check that `credentials: 'include'` is set in config.js `apiCall()`.
3. Verify Flask `SESSION_COOKIE_SAMESITE` is `'None'` (or `'Lax'` when the
   frontend runs on the same origin).  The default `'Lax'` policy will block
   cookies on cross‑site POSTs, which is why the dashboard immediately
   redirected back to login.

**Admin can login but dashboard shows "not authenticated"?**
1. Check Network tab in browser DevTools
2. Look for session cookie in HTTP responses
3. Verify cookie is being sent to manage_election.html requests
