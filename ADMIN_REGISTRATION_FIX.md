# Admin Registration - Fixed Issues

## Problems Identified and Fixed

### 1. **UNIQUE Constraint on pending_otp.email** ❌→✅
**Issue:** The `pending_otp` table had a `UNIQUE` constraint on the `email` column. This caused registration attempts to fail if:
- A user tried to register with the same email twice
- A previous registration attempt failed but the pending_otp record was created
- The backend couldn't delete the old record and create a new one atomically

**Fix Applied:**
- Removed `UNIQUE` constraint from `pending_otp.email` column in `backend/db.py`
- Executed `fix_admin_registration.py` script to drop and recreate the table
- Now admins can retry registration with the same email without errors

### 2. **Missing db.rollback() on Error** ❌→✅
**Issue:** In `backend/app.py` `admin_register()` function, if storing the OTP failed, the transaction was not rolled back properly.

**Fix Applied:**
- Added `db.rollback()` call in the exception handler before closing the connection
- This ensures database consistency if an error occurs during OTP storage

### 3. **Age not preserved during admin registration** ❌→✅
**Issue:**
- `admin_register()` collected the `age` field but did **not** save it to the `pending_otp` row.
- `admin_verify_otp()` then blindly trusted the client to resend age, opening the door to tampering or mismatched data.

**Fix Applied:**
- Store the `age` value in `pending_otp` when registering.
- Modify `admin_verify_otp()` to read the age from the database record (not the request) and use that when inserting into the `admin` table.
- Added console logging so you can confirm the age is carried through during tests.

These changes also resolve the mysterious `age` mismatch you may have noticed when inspecting the admin row after registration.

## Files Modified

1. **backend/db.py**
   - Removed `UNIQUE` constraint from `pending_otp.email` column

2. **backend/app.py** 
   - Added `db.rollback()` in error handling for admin_register endpoint
   - Added commit after DELETE statement for cleanup

3. **fix_admin_registration.py** (New)
   - Script to recreate the pending_otp table with correct schema

## What Now Works

✅ Admin can register with an email  
✅ Admin can retry registration with the same email  
✅ OTP is generated and stored in pending_otp table  
✅ Admin can verify OTP and complete registration  
✅ Error handling is improved with proper transaction management  

## Testing

To test admin registration:
1. Navigate to `admin_register.html`
2. Enter admin details:
   - Full Name: e.g., "Admin User"
   - Email: e.g., "admin@gmail.com"
   - Age: Must be 18+
   - Password: Requires 12+ chars, uppercase, lowercase, digit, special char (@!#$%^&*)
3. Submit registration
4. An OTP will be generated and sent (check email or console in dev mode)
5. Go to admin OTP verification page and enter the OTP
6. Registration completes successfully

## Database State

The `pending_otp` table now has this structure:
```sql
CREATE TABLE pending_otp (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100),  -- No UNIQUE constraint
    otp VARCHAR(6),
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    age INT,
    address TEXT,
    password VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at DATETIME
)
```
