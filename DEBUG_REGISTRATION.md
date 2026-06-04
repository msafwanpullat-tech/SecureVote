# Registration Debug Checklist

## ✅ What I Fixed

1. ✅ **MAIL_SERVER** - Changed from email to `smtp.gmail.com`
2. ✅ **Password placeholder** - Updated to show correct format
3. ✅ Backend restarted with correct config

---

## 📋 Before Testing Again

### You MUST do this:

1. **Get Gmail App Password:**
   - Go: https://myaccount.google.com → Security
   - Enable 2-Step Verification (if needed)
   - Click "App passwords"
   - Select "Mail" and "Windows Computer"
   - Copy the 16-character password (looks like: `abcd efgh ijkl mnop`)

2. **Update backend/app.py Line 19:**
   ```python
   app.config['MAIL_PASSWORD'] = 'abcd efgh ijkl mnop'  # Replace with your App Password
   ```

3. **Save and restart backend**

---

## 🧪 Test Registration

1. Open `register.html` in browser
2. Fill form:
   - First Name: John
   - Last Name: Doe
   - Email: pullatsafvan641@gmail.com
   - Age: 25
   - Address: 123 Main St
   - Password: Test@12345678
   - Confirm: Test@12345678
3. Click "Register"

---

## 🔍 Troubleshooting

### If you see: "Failed to send OTP email"
- Check Gmail credentials are correct
- Make sure you used **App Password**, not regular password
- Check firewall/antivirus isn't blocking SMTP

### If page doesn't respond
- Check browser console (F12)
- Check backend logs in terminal
- Backend must show: `Running on http://127.0.0.1:5000`

### If email doesn't arrive
- Check spam/junk folder
- Wait 2-3 minutes (sometimes delayed)
- Check sent folder on Gmail

---

## 📧 Current Gmail Config

**Username:** pullatsafvan641@gmail.com
**Password:** [You need to add 16-char App Password]
**SMTP Server:** smtp.gmail.com
**Port:** 587
**TLS:** Enabled

---

**Once you add the App Password and restart, registration should work!** ✨
