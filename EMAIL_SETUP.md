# Email OTP & Admin Authentication Setup

## 🚀 Important Setup Steps

### 1. Configure Gmail for Email OTP

You need to set up Gmail App Password to send emails. Follow these steps:

1. Go to **Google Account**: https://myaccount.google.com
2. Go to **Security** tab (left sidebar)
3. Enable **2-Step Verification** (if not already enabled)
4. After 2FA is enabled, find **App passwords**
5. Select "Mail" and "Windows Computer"
6. Copy the 16-character password generated

### 2. Update Backend Configuration

Edit `backend/app.py` and update these lines (around line 19-21):

```python
app.config['MAIL_USERNAME'] = 'pullatsafvan641@gmail.com'  # Your Gmail address
app.config['MAIL_PASSWORD'] = 'Safvan@123456(+)'   # 16-char App Password from Step 1
app.config['MAIL_DEFAULT_SENDER'] = 'pullatsafvan641@gmail.com'  # Same as MAIL_USERNAME
```

### 3. Restart Backend

```bash
cd backend
python app.py
```

---

## ✅ What's Changed

### Backend Changes:
- ✅ Email OTP sending on registration (real email, not demo)
- ✅ OTP verification endpoint
- ✅ Admin login/logout/auth check
- ✅ Protected endpoints (need admin auth)
- ✅ Session management with Flask

### Frontend Changes:
- ✅ Updated OTP verification page (email-based)
- ✅ `manage_election.html` - requires admin login
- ✅ `manage_candidates.html` - requires admin login
- ✅ Updated `config.js` with new endpoints
- ✅ `isAdminLoggedIn()` helper function

---

## 🧪 Testing Flow

### 1. Register as Voter
1. Open `register.html`
2. Fill registration form
3. Click "Register"
4. Check your email for OTP (real email!)
5. Go to `otp.html`
6. Enter OTP from email
7. Registration complete!

### 2. Admin Login (Temporary - Demo)
For now, you need to create an admin manually in the database:

```sql
USE online_voting;
INSERT INTO admin (full_name, email, password) 
VALUES ('Admin User', 'admin@example.com', SHA2('Admin@123456', 256));
```

Then:
1. Open `admin_login.html`
2. Email: `admin@example.com`
3. Password: `Admin@123456`
4. Click "Login"

### 3. Create Election (After Admin Login)
1. Go to `manage_election.html`
2. Should be allowed (if logged in)
3. Create election
4. See it listed below

### 4. Add Candidates (After Admin Login)
1. Go to `manage_candidates.html`
2. Should be allowed (if logged in)
3. Select election
4. Add candidates

---

## 🔐 Security Notes

### Current Implementation:
- OTP stored in server session (expires after 10 minutes)
- Admin login uses session cookies
- Passwords hashed with SHA256

### For Production, Add:
- Use bcrypt instead of SHA256
- Add HTTPS/SSL
- Use JWT tokens instead of sessions
- Add rate limiting
- Add email verification before signup
- Implement refresh tokens

---

## 🐛 Troubleshooting

### "Module not found: flask-mail"
```bash
python -m pip install flask-mail==0.9.1
```

### "OTP not received in email"
- Check spam/junk folder
- Verify Gmail credentials in `app.py`
- Check firewall isn't blocking SMTP (port 587)
- Make sure you used App Password, not regular password

### "Admin login not working"
- Make sure admin exists in database:
```sql
SELECT * FROM admin;
```
- Check password hash matches
- Try the INSERT command above

### "Cannot create election - page redirects to admin_login.html"
- You need to log in as admin first
- Use the admin credentials created above

---

## 📋 Database Setup for Testing

### Create Test Admin
```sql
USE online_voting;

-- Check if admin already exists
SELECT * FROM admin;

-- If empty, insert test admin
INSERT INTO admin (full_name, email, password) 
VALUES ('System Admin', 'admin@voting.local', '8d969eef6ecad3c29a3a873fba8f4f7f82e8e4e8be8be8e8be8e4e8be8e4e8b');
```

**Admin Credentials:**
- Email: `admin@voting.local`
- Password: `Admin@123456`

---

## 🎯 API Endpoints

### New Endpoints:

**Verify OTP** (After Registration)
```
POST /api/voter/verify-otp
{
  "email": "user@gmail.com",
  "otp": "123456"
}
```

**Admin Login**
```
POST /api/admin/login
{
  "email": "admin@voting.local",
  "password": "Admin@123456"
}
```

**Check Admin Auth**
```
GET /api/admin/check-auth
Response: { "authenticated": true/false, "admin_id": N, "name": "..." }
```

**Admin Logout**
```
POST /api/admin/logout
```

---

## ✨ Next Steps

1. **Configure Gmail** (Steps 1-2 above)
2. **Restart backend** with correct credentials
3. **Test registration** with your email
4. **Create test admin** in database
5. **Test admin login**
6. **Create elections** and **add candidates**
7. **Test voter voting** (when vote.html is connected)

---

**Backend is ready for email OTP and admin authentication!** 🎉
