from flask import Flask, request, jsonify, session, send_from_directory
import os
from werkzeug.utils import secure_filename
from flask_cors import CORS
from flask_mail import Mail, Message
from db import get_db, create_tables
import hashlib
import random
import string
from datetime import datetime, timedelta
import secrets

# helper ------------------------------------------------------------------
def generate_voter_code(length=8):
    """Return a random alphanumeric code for a voter."""
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

# Serve frontend static files from project root so frontend and backend share origin
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
app = Flask(__name__, static_folder=PROJECT_ROOT, static_url_path='')

UPLOAD_FOLDER = os.path.join(PROJECT_ROOT, 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Session Configuration for CORS compatibility
# NOTE: browsers treat cookies as "same site" by default. When the frontend
# is served from a different origin/port (e.g. http://localhost:8000 or
# http://localhost:5500) the session cookie will be considered cross‑site, and
# the default 'Lax' policy prevents it from being set on a POST login request or
# sent with `fetch()` calls.  That is why the dashboard would immediately
# redirect back to login – the cookie never arrived/wasn't included.
#
# Two approaches are valid during development:
#  For development with cross-origin requests over HTTP:
#  - SameSite='Lax' allows cookies on top-level navigation (like form submissions, page loads)
#  - SameSite='None' requires Secure=True which means HTTPS only
#  - Using 'Lax' is safer and works with HTTP in development
app.config['SESSION_COOKIE_SECURE'] = False  # Allow HTTP in development (do NOT use in production)
app.config['SESSION_COOKIE_HTTPONLY'] = True  # Protect cookie from JavaScript access
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # Allow cookies on page navigation without HTTPS

app.secret_key = 'your-secret-key-change-in-production'

# Enable CORS for API routes and allow credentials. Specify the exact frontend origins
# so the Access-Control-Allow-Origin header can be set to a real origin when
# Access-Control-Allow-Credentials is true. This is required for cookies to be sent
# from the browser when using `fetch(..., credentials: 'include')`.
CORS(app, supports_credentials=True, resources={
    r"/api/*": {"origins": [
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:5000",
        "http://127.0.0.1:5000",
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ]}
})

# Email Configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'securevote.noreply@gmail.com'  # Your Gmail
app.config['MAIL_PASSWORD'] = 'pmqn eqof zhzy nfmk'  # Gmail App Password (16 chars with spaces)
app.config['MAIL_DEFAULT_SENDER'] = 'securevote.noreply@gmail.com'

mail = Mail(app)

# -------------------- IN-MEMORY OTP STORAGE --------------------
# Store pending registrations in memory (keyed by email)
pending_registrations = {}

# -------------------- AFTER REQUEST - Add CORS headers to all responses --------------------
@app.after_request
def after_request(response):
    """Add CORS headers to all responses, not just preflight"""
    if request.path.startswith('/api/'):
        origin = request.headers.get('Origin', '')
        allowed = [
            "http://localhost:8000",
            "http://127.0.0.1:8000",
            "http://localhost:5000",
            "http://127.0.0.1:5000",
            "http://localhost:5500",
            "http://127.0.0.1:5500"
        ]
        
        # Set CORS headers based on origin
        if origin in allowed:
            response.headers['Access-Control-Allow-Origin'] = origin
            response.headers['Access-Control-Allow-Credentials'] = 'true'
        
        response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS, PUT, DELETE'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
    
    return response

# -------------------- REQUEST LOGGING --------------------
@app.before_request
def log_request():
    # CORS preflight handling for any /api/* endpoint.
    # If a browser issues OPTIONS, we short‑circuit before hitting the route
    # so that Flask doesn't return a 405. Build a proper preflight response
    # including Access-Control-Allow-* headers so browsers accept it.
    if request.method == 'OPTIONS' and request.path.startswith('/api/'):
        print("\n--- Preflight request detected; returning CORS preflight response ---")
        from flask import make_response
        resp = make_response('', 200)
        origin = request.headers.get('Origin', '*')
        # Allow requests only from configured origins (mirrors CORS config)
        allowed = [
            "http://localhost:8000",
            "http://127.0.0.1:8000",
            "http://localhost:5000",
            "http://127.0.0.1:5000",
            "http://localhost:5500",
            "http://127.0.0.1:5500"
        ]
        if origin in allowed:
            resp.headers['Access-Control-Allow-Origin'] = origin
        else:
            resp.headers['Access-Control-Allow-Origin'] = 'null'
        resp.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS, PUT, DELETE'
        requested_headers = request.headers.get('Access-Control-Request-Headers')
        resp.headers['Access-Control-Allow-Headers'] = requested_headers or 'Content-Type'
        resp.headers['Access-Control-Allow-Credentials'] = 'true'
        return resp

    print(f"\n{'='*60}")
    print(f"REQUEST: {request.method} {request.path}")
    print(f"Content-Type: {request.content_type}")
    print(f"Origin: {request.headers.get('Origin', 'NO ORIGIN')}")
    print(f"Session ID: {request.cookies.get('session', 'NO SESSION COOKIE')[:20]}...")
    print(f"Session Data: {dict(session)}")
    if request.method in ['POST', 'PUT']:
        print(f"Body: {request.get_data(as_text=True)}")
    print(f"{'='*60}")
    import sys
    sys.stdout.flush()

@app.after_request
def after_request(response):
    """Log session status after request"""
    if response.status_code in [200, 201]:
        print(f"✓ Response {response.status_code}")
        print(f"  Session now contains: {dict(session)}")
    else:
        print(f"✗ Response {response.status_code}")
    import sys
    sys.stdout.flush()
    return response

# -------------------- AUTO CREATE TABLES --------------------
create_tables()

# -------------------- HELPER FUNCTIONS --------------------
def generate_otp():
    """Generate a 6-digit OTP"""
    return ''.join(random.choices(string.digits, k=6))

def send_otp_email(email, otp):
    """Send OTP to email"""
    try:
        print(f"Creating email message for {email}...")
        html_content = f"""
            <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Email Verification</h2>
                <p>Your OTP for SecureVote registration is:</p>
                <h1 style="color: #0066cc; letter-spacing: 5px;">{otp}</h1>
                <p>This OTP is valid for 10 minutes.</p>
                <p><strong>Do not share this OTP with anyone.</strong></p>
                <hr>
                <p style="color: #666; font-size: 12px;">
                    If you didn't request this, please ignore this email.
                </p>
            </body>
            </html>
            """
        
        msg = Message(
            subject='SecureVote - Email Verification OTP',
            recipients=[email],
            html=html_content
        )
        
        print(f"Sending email to {email}...")
        mail.send(msg)
        print(f"✓ OTP email sent successfully to {email}")
        return True
    except Exception as e:
        print(f"✗ Error sending email to {email}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def send_voter_code_email(email, voter_code, voter_id):
    """Send the assigned voter identifier to the newly registered user."""
    try:
        html_content = f"""
            <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Welcome to SecureVote</h2>
                <p>Your registration is complete! Below are your login details:</p>
                <ul>
                    <li><strong>Numeric Voter ID:</strong> {voter_id}</li>
                    <li><strong>Voter Code:</strong> {voter_code}</li>
                </ul>
                <p>You can use either identifier along with your password to log in.</p>
                <p>Please keep this information safe.</p>
                <hr>
                <p style="color: #666; font-size: 12px;">
                    If you didn't register, please contact the administrator.
                </p>
            </body>
            </html>
        """

        msg = Message(
            subject='SecureVote - Your Voter ID',
            recipients=[email],
            html=html_content
        )

        mail.send(msg)
        print(f"✓ Voter code email sent successfully to {email}")
        return True
    except Exception as e:
        print(f"✗ Error sending voter code email to {email}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def send_password_reset_email(email, reset_url):
    """Send password reset link to email"""
    try:
        html_content = f"""
            <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Password Reset Request</h2>
                <p>We received a request to reset your password. If you requested this, click the link below to reset your password:</p>
                <p><a href=\"{reset_url}\">Reset your password</a></p>
                <p>This link will expire shortly.</p>
                <hr>
                <p style="color: #666; font-size: 12px;">If you didn't request this, please ignore this email.</p>
            </body>
            </html>
        """

        msg = Message(
            subject='SecureVote - Password Reset',
            recipients=[email],
            html=html_content
        )

        mail.send(msg)
        print(f"✓ Password reset email sent successfully to {email}")
        return True
    except Exception as e:
        print(f"✗ Error sending password reset email to {email}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

@app.route("/")
def home():
    return "Backend running successfully"

@app.route("/api/test", methods=["GET", "POST"])
def test():
    """Simple test endpoint to verify backend is working"""
    if request.method == "POST":
        data = request.json or {}
        return jsonify({
            "message": "Test POST successful!",
            "received_data": data
        }), 200
    return jsonify({"message": "Backend is working! Server time: " + str(datetime.now())}), 200


@app.route("/api/debug/otp/<email>", methods=["GET"])
def debug_otp(email):
    """DEBUG ENDPOINT - Show stored OTP for an email"""
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute("""
        SELECT otp, created_at, expires_at
        FROM pending_otp
        WHERE email = %s
    """, (email,))
    
    result = cursor.fetchone()
    cursor.close()
    db.close()
    
    if result:
        stored_otp, created_at, expires_at = result
        return jsonify({
            "email": email,
            "otp": stored_otp,
            "otp_length": len(str(stored_otp)),
            "otp_bytes": [ord(c) for c in str(stored_otp)],
            "stored_type": type(stored_otp).__name__,
            "created_at": str(created_at),
            "expires_at": str(expires_at),
            "still_valid": expires_at > datetime.now()
        }), 200
    else:
        return jsonify({
            "error": f"No pending registration for {email}"
        }), 404


@app.route("/api/debug/admin/<email>", methods=["GET"])  # DEVELOPMENT ONLY
def debug_admin(email):
    """DEBUG: Return stored admin row for given email (id, name, email, age, password hash)"""
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT admin_id, full_name, email, age, password FROM admin WHERE email = %s", (email,))
        row = cursor.fetchone()
        cursor.close()
        db.close()

        if row:
            return jsonify({"admin": row}), 200
        else:
            return jsonify({"error": f"No admin found for {email}"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/debug/test-otp-match", methods=["POST"])
def test_otp_match():
    """DEBUG ENDPOINT - Test OTP matching logic"""
    data = request.json
    email = data.get("email")
    received_otp = data.get("otp")
    
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute("""
        SELECT otp FROM pending_otp WHERE email = %s
    """, (email,))
    
    result = cursor.fetchone()
    cursor.close()
    db.close()
    
    if not result:
        return jsonify({"error": f"No pending for {email}"}), 404
    
    stored = result[0]
    
    # Test the comparison
    stored_str = str(stored).strip()
    received_str = str(received_otp).strip()
    
    return jsonify({
        "stored_otp": stored,
        "received_otp": received_otp,
        "stored_type": type(stored).__name__,
        "received_type": type(received_otp).__name__,
        "stored_str": stored_str,
        "received_str": received_str,
        "stored_len": len(stored_str),
        "received_len": len(received_str),
        "stored_bytes": [ord(c) for c in stored_str],
        "received_bytes": [ord(c) for c in received_str],
        "match_result": stored_str == received_str
    }), 200

# ============================================================
#                    VOTER REGISTRATION
# ============================================================
@app.route("/api/voter/register", methods=["POST", "OPTIONS"])
def voter_register():
    # Handle CORS preflight
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        data = request.json
        print(f"\n--- Registration Request Received ---")
        print(f"Data: {data}")

        first_name = data.get("first_name") if data else None
        last_name = data.get("last_name") if data else None
        email = data.get("email") if data else None
        age = data.get("age") if data else None
        address = data.get("address") if data else None
        password = data.get("password") if data else None

        # basic validation
        if not first_name or not last_name or not email or not password:
            print(f"✗ Missing required fields: first_name={first_name}, last_name={last_name}, email={email}, password={'*****' if password else None}")
            return jsonify({"message": "Missing required fields"}), 400

        # password hashing
        hashed_password = hashlib.sha256(password.encode()).hexdigest()

        db = get_db()
        cursor = db.cursor()

        # check duplicate email
        cursor.execute("SELECT voter_id FROM voter WHERE email=%s", (email,))
        if cursor.fetchone():
            cursor.close()
            db.close()
            print(f"✗ Email {email} already registered")
            return jsonify({"message": "Email already registered"}), 409

        cursor.close()
        db.close()

        # Generate OTP and send email
        otp = generate_otp()
        print(f"Generated OTP: {otp} for email: {email}")
        email_sent = send_otp_email(email, otp)

        if not email_sent:
            print(f"⚠ Failed to send OTP email to {email} - continuing in development mode (OTP will still be stored)")
            email_failed = True
        else:
            email_failed = False

        # Store registration data in DATABASE (not in-memory)
        db = get_db()
        cursor = db.cursor()
        
        import sys
        print(f"\n>>> ATTEMPTING TO STORE OTP IN DATABASE", file=sys.stderr)
        print(f">>> Email: {email}, OTP: {otp}", file=sys.stderr)
        sys.stderr.flush()
        
        try:
            # Delete any existing pending OTP for this email (cleanup)
            cursor.execute("DELETE FROM pending_otp WHERE email=%s", (email,))
            print(f">>> Deleted old records", file=sys.stderr)
            sys.stderr.flush()
            
            # Insert new pending OTP record
            expiry = datetime.now() + timedelta(minutes=10)
            print(f">>> Expiry: {expiry}", file=sys.stderr)
            sys.stderr.flush()
            
            cursor.execute("""
                INSERT INTO pending_otp 
                (email, otp, first_name, last_name, age, address, password, expires_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (email, otp, first_name, last_name, age, address, hashed_password, expiry))
            
            print(f">>> INSERT statement executed", file=sys.stderr)
            sys.stderr.flush()
            
            db.commit()
            
            print(f"✓ Stored pending OTP in database for {email}", file=sys.stderr)
            print(f"✓ STORAGE SUCCESS", file=sys.stderr)
            sys.stderr.flush()
        except Exception as e:
            print(f"✗ FAILED TO STORE OTP: {str(e)}", file=sys.stderr)
            print(f"✗ Exception type: {type(e)}", file=sys.stderr)
            import traceback
            traceback.print_exc(file=sys.stderr)
            sys.stderr.flush()
            cursor.close()
            db.close()
            return jsonify({"message": "Failed to process registration"}), 500
        finally:
            cursor.close()
            db.close()

        print(f"✓ Registration initiated successfully. Awaiting OTP verification from {email}")
        return jsonify({
            "message": "OTP sent to your email. Please verify to complete registration.",
            "email": email,
            "otp": otp,  # FOR DEVELOPMENT TESTING ONLY - Remove in production!
            "email_failed": email_failed
        }), 200
    
    except Exception as e:
        print(f"✗✗✗ ERROR in voter_register: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"message": f"Server error: {str(e)}"}), 500


# ============================================================
#                    VERIFY OTP & COMPLETE REGISTRATION
# ============================================================
@app.route("/api/voter/verify-otp", methods=["POST"])
def verify_otp():
    data = request.json
    email = data.get("email") if data else None
    otp = data.get("otp") if data else None

    print(f"\n--- OTP VERIFICATION ---")
    print(f"Email: {email}")
    print(f"OTP Received: '{otp}'")

    if not email or not otp:
        print(f"FAIL: Missing email or OTP")
        return jsonify({"message": "Missing email or OTP"}), 400

    # Get database connection
    db = get_db()
    cursor = db.cursor()

    try:
        # Check if pending OTP exists in database
        cursor.execute("""
            SELECT id, otp, first_name, last_name, age, address, password, expires_at
            FROM pending_otp
            WHERE email = %s
        """, (email,))
        
        result = cursor.fetchone()
        
        if not result:
            print(f"FAIL: No pending registration for {email}")
            cursor.close()
            db.close()
            return jsonify({"message": "No pending registration found. Please register again."}), 400

        pending_id, stored_otp, first_name, last_name, age, address, hashed_password, expires_at = result
        
        print(f"Stored OTP: '{stored_otp}'")
        print(f"Received OTP: '{otp}'")
        
        # Check if OTP expired
        if expires_at < datetime.now():
            cursor.execute("DELETE FROM pending_otp WHERE id = %s", (pending_id,))
            db.commit()
            print(f"FAIL: OTP expired")
            cursor.close()
            db.close()
            return jsonify({"message": "OTP expired. Please register again."}), 400

        # Compare OTPs (strip whitespace just in case)
        if str(stored_otp).strip() != str(otp).strip():
            print(f"FAIL: OTP mismatch")
            cursor.close()
            db.close()
            return jsonify({"message": "Invalid OTP"}), 401

        print(f"SUCCESS: OTP matched!")
        
        # OTP is valid - now insert voter into voter table
        # generate a unique voter code; ensure it doesn't collide
        voter_code = generate_voter_code(8)
        # keep trying if code happens to exist
        existing = True
        while existing:
            cursor.execute("SELECT voter_id FROM voter WHERE voter_code=%s", (voter_code,))
            if cursor.fetchone():
                voter_code = generate_voter_code(8)
            else:
                existing = False

        # Get the first admin ID to assign this voter to
        cursor.execute("SELECT admin_id FROM admin ORDER BY admin_id LIMIT 1")
        admin_result = cursor.fetchone()
        admin_id = admin_result[0] if admin_result else None
        
        cursor.execute("""
            INSERT INTO voter
            (voter_code, first_name, last_name, email, age, address, password, admin_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (voter_code, first_name, last_name, email, age, address, hashed_password, admin_id))
        
        db.commit()
        voter_id = cursor.lastrowid
        print(f"Voter inserted: ID {voter_id}, code {voter_code}, assigned to admin {admin_id}")
        
        # Delete pending OTP record
        cursor.execute("DELETE FROM pending_otp WHERE email = %s", (email,))
        db.commit()
        
        cursor.close()
        db.close()

        # Send email with voter credentials
        send_voter_code_email(email, voter_code, voter_id)

        # respond with voter code so client can display if desired
        return jsonify({
            "message": "Registration complete",
            "voter_id": voter_id,
            "voter_code": voter_code
        }), 200
        
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        cursor.close()
        db.close()
        return jsonify({"message": "Registration verification failed"}), 400


# ============================================================
#               PASSWORD RESET (VOTER)
# ============================================================
@app.route("/api/voter/request-password-reset", methods=["POST", "OPTIONS"])
def request_password_reset():
    if request.method == 'OPTIONS':
        return '', 200

    data = request.json
    email = data.get('email') if data else None

    if not email:
        return jsonify({"message": "Missing email"}), 400

    db = get_db()
    cursor = db.cursor()

    try:
        cursor.execute("SELECT voter_id FROM voter WHERE email=%s", (email,))
        if not cursor.fetchone():
            cursor.close()
            db.close()
            # Do not reveal whether email exists
            return jsonify({"message": "If the email exists, a reset link has been sent."}), 200

        # Generate secure token
        token = secrets.token_urlsafe(32)
        expires = datetime.now() + timedelta(minutes=30)

        # Remove existing tokens and insert new one
        cursor.execute("DELETE FROM password_reset WHERE email=%s", (email,))
        cursor.execute("INSERT INTO password_reset (email, token, expires_at) VALUES (%s, %s, %s)", (email, token, expires))
        db.commit()

        # Compose reset URL using host
        reset_url = request.host_url.rstrip('/') + '/reset_password.html?token=' + token
        email_sent = send_password_reset_email(email, reset_url)

        cursor.close()
        db.close()

        if not email_sent:
            return jsonify({"message": "Failed to send reset email"}), 500

        return jsonify({"message": "If the email exists, a reset link has been sent."}), 200

    except Exception as e:
        print(f"✗ Error in request_password_reset: {str(e)}")
        import traceback
        traceback.print_exc()
        cursor.close()
        db.close()
        return jsonify({"message": "Server error"}), 500


@app.route("/api/voter/reset-password", methods=["POST"])
def reset_password():
    data = request.json
    token = data.get('token') if data else None
    new_password = data.get('new_password') if data else None

    if not token or not new_password:
        return jsonify({"message": "Missing token or new password"}), 400

    db = get_db()
    cursor = db.cursor()

    try:
        cursor.execute("SELECT email, expires_at FROM password_reset WHERE token=%s", (token,))
        row = cursor.fetchone()
        if not row:
            cursor.close()
            db.close()
            return jsonify({"message": "Invalid or expired token"}), 400

        email, expires_at = row
        if expires_at < datetime.now():
            cursor.execute("DELETE FROM password_reset WHERE token=%s", (token,))
            db.commit()
            cursor.close()
            db.close()
            return jsonify({"message": "Token expired"}), 400

        hashed = hashlib.sha256(new_password.encode()).hexdigest()
        cursor.execute("UPDATE voter SET password=%s WHERE email=%s", (hashed, email))
        cursor.execute("DELETE FROM password_reset WHERE email=%s", (email,))
        db.commit()

        cursor.close()
        db.close()
        return jsonify({"message": "Password reset successful"}), 200

    except Exception as e:
        print(f"✗ Error in reset_password: {str(e)}")
        import traceback
        traceback.print_exc()
        cursor.close()
        db.close()
        return jsonify({"message": "Server error"}), 500


# ============================================================
#                    VOTER LOGIN
# ============================================================
@app.route("/api/voter/login", methods=["POST"])
def voter_login():
    data = request.json
    identifier = data.get("email") or data.get("identifier")
    password = data.get("password")

    if not identifier or not password:
        return jsonify({"message": "Missing identifier or password"}), 400

    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    db = get_db()
    cursor = db.cursor(dictionary=True)

    # determine if identifier is numeric (could be voter_id) or alphanumeric code/email
    voter = None
    try:
        if identifier.isdigit():
            # try numeric id first
            cursor.execute(
                "SELECT voter_id, first_name, voter_code FROM voter "
                "WHERE (voter_id=%s OR email=%s OR voter_code=%s) AND password=%s",
                (int(identifier), identifier, identifier, hashed_password)
            )
        else:
            cursor.execute(
                "SELECT voter_id, first_name, voter_code FROM voter "
                "WHERE (email=%s OR voter_code=%s) AND password=%s",
                (identifier, identifier, hashed_password)
            )
        voter = cursor.fetchone()
    except Exception:
        # in case identifier.isdigit() raises (unlikely)
        cursor.execute(
            "SELECT voter_id, first_name, voter_code FROM voter "
            "WHERE (email=%s OR voter_code=%s) AND password=%s",
            (identifier, identifier, hashed_password)
        )
        voter = cursor.fetchone()

    cursor.close()
    db.close()

    if voter:
        return jsonify({
            "message": "Login successful",
            "voter_id": voter["voter_id"],
            "name": voter["first_name"],
            "voter_code": voter.get("voter_code")
        })
    else:
        return jsonify({"message": "Invalid credentials"}), 401


# ============================================================
#                    CAST VOTE
# ============================================================
@app.route("/api/vote", methods=["POST"])
def cast_vote():
    """
    Cast a vote for a candidate in an election.
    Enforces one-vote-per-voter-per-election at database level via UNIQUE constraint.
    
    Request body:
    {
        "voter_id": int,
        "election_id": int,
        "candidate_id": int
    }
    """
    data = request.json

    voter_id = data.get("voter_id")
    election_id = data.get("election_id")
    candidate_id = data.get("candidate_id")

    # Validation
    if not voter_id or not election_id or not candidate_id:
        return jsonify({"message": "Missing vote data. Required: voter_id, election_id, candidate_id"}), 400

    print(f"\n=== VOTE CASTING ===")
    print(f"Voter {voter_id} voting for candidate {candidate_id} in election {election_id}")

    db = get_db()
    cursor = db.cursor(dictionary=True)

    try:
        # Verify voter exists
        cursor.execute("SELECT voter_id FROM voter WHERE voter_id=%s", (voter_id,))
        if not cursor.fetchone():
            cursor.close()
            db.close()
            return jsonify({"message": "Voter not found"}), 404

        # Verify election exists
        cursor.execute("SELECT election_id FROM election WHERE election_id=%s", (election_id,))
        if not cursor.fetchone():
            cursor.close()
            db.close()
            return jsonify({"message": "Election not found"}), 404

        # Verify candidate exists and belongs to election
        cursor.execute(
            "SELECT candidate_id FROM candidate WHERE candidate_id=%s AND election_id=%s",
            (candidate_id, election_id)
        )
        if not cursor.fetchone():
            cursor.close()
            db.close()
            return jsonify({"message": "Candidate not found in this election"}), 404

        # Check if voter already voted in this election (before insert to get better error)
        cursor.execute(
            "SELECT vote_id FROM vote WHERE voter_id=%s AND election_id=%s",
            (voter_id, election_id)
        )
        if cursor.fetchone():
            cursor.close()
            db.close()
            print(f"✗ Voter {voter_id} already voted in election {election_id}")
            return jsonify({
                "message": "You have already voted in this election. One vote per election is allowed.",
                "error_code": "ALREADY_VOTED"
            }), 409

        # Insert vote - UNIQUE(voter_id, election_id) constraint in database prevents duplicates
        cursor.execute(
            """
            INSERT INTO vote (voter_id, election_id, candidate_id)
            VALUES (%s, %s, %s)
            """,
            (voter_id, election_id, candidate_id)
        )
        db.commit()
        print(f"✓ Vote recorded successfully")

    except Exception as e:
        db.rollback()
        cursor.close()
        db.close()
        print(f"✗ Error casting vote: {str(e)}")
        
        # Check if it's a constraint violation (shouldn't happen due to check above, but just in case)
        if "UNIQUE" in str(e) or "Duplicate" in str(e):
            return jsonify({
                "message": "You have already voted in this election",
                "error_code": "ALREADY_VOTED"
            }), 409
        
        return jsonify({"message": "Failed to cast vote"}), 500

    cursor.close()
    db.close()

    return jsonify({
        "message": "Vote cast successfully",
        "voter_id": voter_id,
        "election_id": election_id,
        "candidate_id": candidate_id
    }), 201


# ============================================================
#                    CREATE ELECTION
# ============================================================
@app.route("/api/election/create", methods=["POST", "OPTIONS"])
def create_election():
    # OPTIONS handled by before_request; proceed only for real POSTs
    # Check if admin is logged in
    if 'admin_id' not in session:
        print(f"✗ Unauthorized attempt to create election (no session)")
        return jsonify({"message": "Admin authentication required. Please log in."}), 401
    
    admin_id = session.get('admin_id')
    print(f"\n--- CREATE ELECTION REQUEST (Admin ID: {admin_id}) ---")
    
    data = request.json
    print(f"Request data: {data}")
    
    title = data.get("title")
    start_time = data.get("start_time")
    end_time = data.get("end_time")
    status = data.get("status", "pending")

    if not title or not start_time or not end_time:
        print(f"✗ Missing required fields")
        return jsonify({"message": "Missing required fields: title, start_time, end_time"}), 400

    db = get_db()
    cursor = db.cursor()

    try:
        # Convert datetime-local format from browser if needed
        # Browser sends: "2026-02-28T15:30" -> MySQL needs: "2026-02-28 15:30:00"
        if 'T' in start_time and len(start_time) == 16:  # datetime-local format
            start_time = start_time.replace('T', ' ') + ':00'
        if 'T' in end_time and len(end_time) == 16:  # datetime-local format
            end_time = end_time.replace('T', ' ') + ':00'
        
        print(f"Converting times: start={start_time}, end={end_time}")
        
        cursor.execute(
            """
            INSERT INTO election (admin_id, title, status, start_time, end_time)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (admin_id, title, status, start_time, end_time)
        )
        db.commit()
        election_id = cursor.lastrowid
        print(f"✓ Election created: ID {election_id}, title '{title}'")
    except Exception as e:
        print(f"✗ Error creating election: {str(e)}")
        import traceback
        traceback.print_exc()
        cursor.close()
        db.close()
        return jsonify({"message": f"Failed to create election: {str(e)}"}), 400

    cursor.close()
    db.close()

    return jsonify({
        "message": "Election created successfully",
        "election_id": election_id
    }), 201


# ============================================================
#                    DELETE ELECTION
# ============================================================
@app.route("/api/election/<int:election_id>", methods=["DELETE", "OPTIONS"])
def delete_election(election_id):
    """Delete an election (admin only, owner only)"""
    # Check if admin is logged in
    if 'admin_id' not in session:
        auth_header = request.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            token = auth_header[7:]
            token_data = verify_admin_token(token)
            if not token_data:
                return jsonify({"error": "Admin not authenticated"}), 401
            admin_id = token_data.get('admin_id')
        else:
            return jsonify({"error": "Admin not authenticated"}), 401
    else:
        admin_id = session.get('admin_id')
    
    print(f"\n--- DELETE ELECTION REQUEST (Admin ID: {admin_id}, Election ID: {election_id}) ---")
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    try:
        # Verify the election exists and belongs to this admin
        cursor.execute("""
            SELECT election_id, admin_id, title
            FROM election
            WHERE election_id = %s
        """, (election_id,))
        
        election = cursor.fetchone()
        
        if not election:
            print(f"✗ Election not found: {election_id}")
            cursor.close()
            db.close()
            return jsonify({"error": f"Election {election_id} not found"}), 404
        
        if election['admin_id'] != admin_id:
            print(f"✗ Admin {admin_id} does not own election {election_id}")
            cursor.close()
            db.close()
            return jsonify({"error": "You do not have permission to delete this election"}), 403
        
        # Delete votes first (due to foreign key constraint)
        cursor.execute("DELETE FROM vote WHERE election_id = %s", (election_id,))
        
        # Delete candidates
        cursor.execute("DELETE FROM candidate WHERE election_id = %s", (election_id,))
        
        # Delete the election
        cursor.execute("DELETE FROM election WHERE election_id = %s", (election_id,))
        
        db.commit()
        print(f"✓ Election {election_id} ({election['title']}) deleted successfully by admin {admin_id}")
        
        cursor.close()
        db.close()
        
        return jsonify({
            "message": f"Election '{election['title']}' deleted successfully",
            "election_id": election_id
        }), 200
        
    except Exception as e:
        print(f"✗ Error deleting election: {str(e)}")
        import traceback
        traceback.print_exc()
        cursor.close()
        db.close()
        return jsonify({"error": f"Failed to delete election: {str(e)}"}), 500


# ============================================================
#                    GET ALL ELECTIONS
# ============================================================
@app.route("/api/elections", methods=["GET"])
def get_elections():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT election_id, title, status, start_time, end_time, created_at FROM election ORDER BY election_id DESC")
    raw = cursor.fetchall()

    elections = []
    # Use local server time to compare with DB-stored naive datetimes
    now = datetime.now()
    print(f"/api/elections: server now = {now.isoformat()}")
    for e in raw:
        try:
            start = e.get('start_time')
            end = e.get('end_time')
            status = (e.get('status') or '').strip().lower()
            # Compute server-side is_open using UTC-aware comparison
            time_open = False
            try:
                if start and end:
                    # assume DB datetimes are naive local or UTC; compare using utcnow vs stored datetimes
                    time_open = (start <= now and now <= end)
            except Exception:
                time_open = False

            status_open = status in ('open', 'live', 'active')
            is_open = bool(status_open or time_open)

            elections.append({
                'election_id': e.get('election_id'),
                'title': e.get('title'),
                'status': e.get('status'),
                'start_time': e.get('start_time').isoformat() if e.get('start_time') else None,
                'end_time': e.get('end_time').isoformat() if e.get('end_time') else None,
                'created_at': e.get('created_at').isoformat() if e.get('created_at') else None,
                'is_open': is_open
            })
        except Exception as conv_err:
            print('Error converting election row:', conv_err)
            continue

    cursor.close()
    db.close()
    # Debug: log computed elections and is_open flags on server-side
    try:
        print('\n--- /api/elections computed payload ---')
        print(json.dumps(elections, default=str, indent=2))
        print('--- end payload ---\n')
    except Exception as e:
        print('Could not print elections payload:', e)

    return jsonify({'elections': elections})


# ============================================================
#                    UPLOADS STATIC
# ============================================================
@app.route('/uploads/<path:filename>', methods=['GET'])
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


# ============================================================
#                    CREATE CANDIDATE
# ============================================================
@app.route("/api/candidate/create", methods=["POST"])
def create_candidate():
    # Accept form-data for file uploads: candidate_photo and party_logo
    election_id = request.form.get("election_id") or request.json and request.json.get("election_id")
    name = request.form.get("name") or request.json and request.json.get("name")
    description = request.form.get("description") or request.json and request.json.get("description") or ""
    party_name = request.form.get("party_name") or request.json and request.json.get("party_name") or ""

    if not election_id or not name:
        return jsonify({"message": "Missing required fields"}), 400

    candidate_photo_path = None
    party_logo_path = None

    # Persist upload files if provided
    candidate_photo_file = request.files.get('candidate_photo')
    party_logo_file = request.files.get('party_logo')

    def save_upload_file(file_obj, prefix):
        if file_obj and file_obj.filename:
            filename = secure_filename(file_obj.filename)
            timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S%f')
            dest_name = f"{prefix}_{timestamp}_{filename}"
            dest_path = os.path.join(UPLOAD_FOLDER, dest_name)
            file_obj.save(dest_path)
            return f"/uploads/{dest_name}"
        return None

    candidate_photo_path = save_upload_file(candidate_photo_file, 'candidate_photo')
    party_logo_path = save_upload_file(party_logo_file, 'party_logo')

    db = get_db()
    cursor = db.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO candidate (election_id, name, description, party_name, candidate_photo, party_logo)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (election_id, name, description, party_name, candidate_photo_path, party_logo_path)
        )
        db.commit()
        candidate_id = cursor.lastrowid
    except Exception as e:
        print(f"Error creating candidate: {e}")
        cursor.close()
        db.close()
        return jsonify({"message": "Failed to create candidate"}), 400

    cursor.close()
    db.close()

    return jsonify({
        "message": "Candidate added successfully",
        "candidate_id": candidate_id,
        "candidate_photo": candidate_photo_path,
        "party_logo": party_logo_path
    }), 201


# ============================================================
#                    ADMIN STATISTICS (UPDATED)
# ============================================================
@app.route("/api/admin/statistics", methods=["GET"])
def admin_statistics_updated():
    """Return counts for elections, candidates, voters and votes owned by logged-in admin."""
    admin_id = session.get('admin_id')
    if not admin_id:
        auth_header = request.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            token = auth_header[7:]
            token_data = verify_admin_token(token)
            if token_data:
                admin_id = token_data.get('admin_id')
    if not admin_id:
        return jsonify({"success": False, "error": "Admin not authenticated"}), 401

    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM election WHERE admin_id = %s", (admin_id,))
        total_elections = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM candidate c "
            "JOIN election e ON c.election_id = e.election_id "
            "WHERE e.admin_id = %s", (admin_id,)
        )
        total_candidates = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM voter WHERE admin_id = %s", (admin_id,))
        total_voters = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM vote v "
            "JOIN candidate c ON v.candidate_id = c.candidate_id "
            "JOIN election e ON c.election_id = e.election_id "
            "WHERE e.admin_id = %s", (admin_id,)
        )
        total_votes = cursor.fetchone()[0]

        cursor.close()
        db.close()

        return jsonify({
            "success": True,
            "data": {
                "total_elections": total_elections,
                "total_candidates": total_candidates,
                "total_voters": total_voters,
                "total_votes": total_votes
            }
        }), 200
    except Exception as e:
        cursor.close()
        db.close()
        return jsonify({"success": False, "error": str(e)}), 500


# ============================================================
#                    UPDATE CANDIDATE
# ============================================================
@app.route("/api/candidate/<int:candidate_id>", methods=["PATCH", "OPTIONS"])
def update_candidate(candidate_id):
    """Update a candidate's information"""
    if request.method == 'OPTIONS':
        return '', 200

    data = request.form or request.json or {}
    name = data.get("name")
    description = data.get("description")
    party_name = data.get("party_name")

    if not name:
        return jsonify({"error": "Candidate name is required"}), 400

    # Optional file replacements
    candidate_photo_file = request.files.get('candidate_photo')
    party_logo_file = request.files.get('party_logo')

    def save_upload_file(file_obj, prefix):
        if file_obj and file_obj.filename:
            filename = secure_filename(file_obj.filename)
            timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S%f')
            dest_name = f"{prefix}_{timestamp}_{filename}"
            dest_path = os.path.join(UPLOAD_FOLDER, dest_name)
            file_obj.save(dest_path)
            return f"/uploads/{dest_name}"
        return None

    candidate_photo_path = save_upload_file(candidate_photo_file, 'candidate_photo')
    party_logo_path = save_upload_file(party_logo_file, 'party_logo')

    db = get_db()
    cursor = db.cursor()

    try:
        # Verify candidate exists
        cursor.execute("SELECT candidate_id FROM candidate WHERE candidate_id = %s", (candidate_id,))
        if not cursor.fetchone():
            cursor.close()
            db.close()
            return jsonify({"error": "Candidate not found"}), 404

        update_fields = []
        update_values = []

        update_fields.append('name = %s')
        update_values.append(name)

        update_fields.append('description = %s')
        update_values.append(description or '')

        if party_name is not None:
            update_fields.append('party_name = %s')
            update_values.append(party_name)

        if candidate_photo_path:
            update_fields.append('candidate_photo = %s')
            update_values.append(candidate_photo_path)

        if party_logo_path:
            update_fields.append('party_logo = %s')
            update_values.append(party_logo_path)

        update_values.append(candidate_id)

        cursor.execute(f"UPDATE candidate SET {', '.join(update_fields)} WHERE candidate_id = %s", tuple(update_values))

        db.commit()
        cursor.close()
        db.close()

        return jsonify({
            "message": "Candidate updated successfully",
            "candidate_id": candidate_id
        }), 200

    except Exception as e:
        print(f"Error updating candidate: {str(e)}")
        cursor.close()
        db.close()
        return jsonify({"error": f"Failed to update candidate: {str(e)}"}), 500


# ============================================================
#                    DELETE CANDIDATE
# ============================================================
@app.route("/api/candidate/<int:candidate_id>", methods=["DELETE", "OPTIONS"])
def delete_candidate(candidate_id):
    """Delete a candidate"""
    if request.method == 'OPTIONS':
        return '', 200

    db = get_db()
    cursor = db.cursor()

    try:
        # Verify candidate exists
        cursor.execute("SELECT candidate_id FROM candidate WHERE candidate_id = %s", (candidate_id,))
        if not cursor.fetchone():
            cursor.close()
            db.close()
            return jsonify({"error": "Candidate not found"}), 404

        # Delete votes first (due to foreign key constraint)
        cursor.execute("DELETE FROM vote WHERE candidate_id = %s", (candidate_id,))

        # Delete candidate
        cursor.execute("DELETE FROM candidate WHERE candidate_id = %s", (candidate_id,))

        db.commit()
        cursor.close()
        db.close()

        return jsonify({
            "message": "Candidate deleted successfully",
            "candidate_id": candidate_id
        }), 200

    except Exception as e:
        print(f"Error deleting candidate: {str(e)}")
        cursor.close()
        db.close()
        return jsonify({"error": f"Failed to delete candidate: {str(e)}"}), 500


# ============================================================
#                    GET CANDIDATES FOR ELECTION
# ============================================================
@app.route("/api/election/<int:election_id>/candidates", methods=["GET"])
def get_candidates(election_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Get election info
    cursor.execute("SELECT * FROM election WHERE election_id=%s", (election_id,))
    election = cursor.fetchone()

    if not election:
        cursor.close()
        db.close()
        return jsonify({"message": "Election not found"}), 404

    cursor.execute("SELECT * FROM candidate WHERE election_id=%s", (election_id,))
    candidates = cursor.fetchall()

    cursor.close()
    db.close()

    return jsonify({"election": election, "candidates": candidates})


# ============================================================
#                    GET ELECTION RESULTS
# ============================================================
@app.route("/api/election/<int:election_id>/results", methods=["GET"])
def get_results(election_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Get election info
    cursor.execute("SELECT * FROM election WHERE election_id=%s", (election_id,))
    election = cursor.fetchone()

    if not election:
        cursor.close()
        db.close()
        return jsonify({"message": "Election not found"}), 404

    # Get candidates with vote counts
    cursor.execute(
        """
        SELECT c.candidate_id, c.name, c.description, COUNT(v.vote_id) as votes
        FROM candidate c
        LEFT JOIN vote v ON c.candidate_id = v.candidate_id AND v.election_id = %s
        WHERE c.election_id = %s
        GROUP BY c.candidate_id, c.name, c.description
        ORDER BY votes DESC
        """,
        (election_id, election_id)
    )
    results = cursor.fetchall()

    cursor.close()
    db.close()

    return jsonify({
        "election": election,
        "results": results
    })


# ============================================================
#                    PUBLISH RESULTS
# ============================================================
@app.route("/api/election/<int:election_id>/publish", methods=["POST"])
def publish_results(election_id):
    db = get_db()
    cursor = db.cursor()

    try:
        cursor.execute(
            "UPDATE election SET status=%s WHERE election_id=%s",
            ("published", election_id)
        )
        db.commit()
    except Exception:
        cursor.close()
        db.close()
        return jsonify({"message": "Failed to publish results"}), 400

    cursor.close()
    db.close()

    return jsonify({"message": "Results published successfully"})


# ============================================================
#                    ADMIN REGISTRATION
# ============================================================
@app.route("/api/admin/register", methods=["POST", "OPTIONS"])
def admin_register():
    # Handle CORS preflight (redundant due to before_request guard but safe)
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        data = request.json
        print(f"\n--- Admin Registration Request Received ---")
        print(f"Data: {data}")

        fullName = data.get("fullName") if data else None
        email = data.get("email") if data else None
        age = data.get("age") if data else None
        password = data.get("password") if data else None

        # basic validation
        if not fullName or not email or not password:
            print(f"✗ Missing required fields")
            return jsonify({"message": "Missing required fields"}), 400

        # password hashing
        hashed_password = hashlib.sha256(password.encode()).hexdigest()

        db = get_db()
        cursor = db.cursor()

        # check duplicate email
        cursor.execute("SELECT admin_id FROM admin WHERE email=%s", (email,))
        if cursor.fetchone():
            cursor.close()
            db.close()
            print(f"✗ Email {email} already registered as admin")
            return jsonify({"message": "Email already registered"}), 409

        cursor.close()
        db.close()

        # Generate OTP and send email
        otp = generate_otp()
        print(f"Generated OTP: {otp} for admin email: {email}")
        email_sent = send_otp_email(email, otp)

        if not email_sent:
            print(f"⚠ Failed to send OTP email to {email} - continuing in development mode (OTP will still be stored)")
            email_failed = True
        else:
            email_failed = False

        # Store admin registration data in DATABASE (include age)
        db = get_db()
        cursor = db.cursor()
        
        try:
            # Delete any existing pending OTP for this email (cleanup)
            cursor.execute("DELETE FROM pending_otp WHERE email=%s", (email,))
            db.commit()
            print(f"✓ Cleaned up old pending OTP for {email}")
            
            # Insert new pending OTP record (age saved for later)
            expiry = datetime.now() + timedelta(minutes=10)
            
            cursor.execute("""
                INSERT INTO pending_otp 
                (email, otp, first_name, age, password, expires_at)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (email, otp, fullName, age, hashed_password, expiry))
            
            db.commit()
            print(f"✓ Stored pending admin OTP in database for {email} (age={age})")
        except Exception as e:
            print(f"✗ FAILED TO STORE ADMIN OTP: {str(e)}")
            import traceback
            traceback.print_exc()
            db.rollback()
            cursor.close()
            db.close()
            return jsonify({"message": "Failed to process registration"}), 500
        finally:
            cursor.close()
            db.close()

        print(f"✓ Admin registration initiated successfully. Awaiting OTP verification from {email}")
        # NOTE: Returning the OTP below is ONLY for development/testing convenience.
        # Remove the "otp" field before deploying to production.
        return jsonify({
            "message": "OTP sent to your email. Please verify to complete registration.",
            "email": email,
            "otp": otp,
            "email_failed": email_failed,
            "success": True
        }), 200
    
    except Exception as e:
        print(f"✗✗✗ ERROR in admin_register: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"message": f"Server error: {str(e)}"}), 500


# ============================================================
#                    ADMIN VERIFY OTP
# ============================================================
@app.route("/api/admin/verify-otp", methods=["POST", "OPTIONS"])
def admin_verify_otp():
    # preflight handled earlier, but allow explicit return
    if request.method == 'OPTIONS':
        return '', 200

    data = request.json
    email = data.get("email") if data else None
    otp = data.get("otp") if data else None
    # age no longer trusted from request; will pull from pending record

    print(f"\n--- Admin OTP VERIFICATION ---")
    print(f"Email: {email}")
    print(f"OTP Received: '{otp}'")

    if not email or not otp:
        print(f"FAIL: Missing email or OTP")
        return jsonify({"message": "Missing email or OTP"}), 400

    # Get database connection
    db = get_db()
    cursor = db.cursor()

    try:
        # Check if pending OTP exists in database
        cursor.execute("""
            SELECT id, otp, first_name, age, password, expires_at
            FROM pending_otp
            WHERE email = %s
        """, (email,))
        
        result = cursor.fetchone()
        
        if not result:
            print(f"FAIL: No pending registration for {email}")
            cursor.close()
            db.close()
            return jsonify({"message": "No pending registration found. Please register again."}), 400

        pending_id, stored_otp, fullName, stored_age, hashed_password, expires_at = result
        
        print(f"Stored OTP: '{stored_otp}'")
        print(f"Received OTP: '{otp}'")
        
        # Check if OTP expired
        if expires_at < datetime.now():
            cursor.execute("DELETE FROM pending_otp WHERE id = %s", (pending_id,))
            db.commit()
            print(f"FAIL: OTP expired")
            cursor.close()
            db.close()
            return jsonify({"message": "OTP expired. Please register again."}), 400

        # Compare OTPs (strip whitespace just in case)
        if str(stored_otp).strip() != str(otp).strip():
            print(f"FAIL: OTP mismatch")
            cursor.close()
            db.close()
            return jsonify({"message": "Invalid OTP"}), 401

        print(f"SUCCESS: OTP matched!")
        
        # OTP is valid - now insert admin into admin table
        cursor.execute("""
            INSERT INTO admin
            (full_name, email, age, password)
            VALUES (%s, %s, %s, %s)
        """, (fullName, email, stored_age, hashed_password))
        
        db.commit()
        admin_id = cursor.lastrowid
        print(f"Admin inserted: ID {admin_id}")
        
        # Delete pending OTP record
        cursor.execute("DELETE FROM pending_otp WHERE email = %s", (email,))
        db.commit()
        
        cursor.close()
        db.close()
        
        return jsonify({
            "message": "Admin registration completed successfully!",
            "admin_id": admin_id,
            "success": True
        }), 201
        
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        cursor.close()
        db.close()
        return jsonify({"message": "Registration verification failed"}), 400


# ============================================================
#         TOKEN-BASED AUTH (for cross-origin support)
# ============================================================
import base64
import json

# Generate a simple token for admin auth (not cryptographically secure, for dev only)
def generate_admin_token(admin_id, admin_name):
    """Generate a simple token for admin authentication"""
    token_data = {
        'admin_id': admin_id,
        'admin_name': admin_name,
        'timestamp': str(datetime.now())
    }
    token_str = json.dumps(token_data)
    # Base64 encode for simple token (NOT FOR PRODUCTION - use JWT instead)
    token = base64.b64encode(token_str.encode()).decode()
    return token

def verify_admin_token(token):
    """Verify and decode admin token"""
    try:
        decoded = base64.b64decode(token.encode()).decode()
        data = json.loads(decoded)
        return data
    except:
        return None

# ============================================================
#                    ADMIN LOGIN (with token)
# ============================================================
@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    data = request.json
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"message": "Missing email or password"}), 400

    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT admin_id, full_name FROM admin WHERE email=%s AND password=%s",
        (email, hashed_password)
    )
    admin = cursor.fetchone()

    cursor.close()
    db.close()

    if admin:
        # Create both session (for server) and token (for client)
        session['admin_id'] = admin['admin_id']
        session['admin_name'] = admin['full_name']
        
        # Generate token for client-side auth (in case cookies don't work)
        token = generate_admin_token(admin['admin_id'], admin['full_name'])
        
        return jsonify({
            "message": "Login successful",
            "admin_id": admin['admin_id'],
            "name": admin['full_name'],
            "token": token  # Include token for client-side storage
        }), 200
    else:
        return jsonify({"message": "Invalid credentials"}), 401


# ============================================================
#                    ADMIN LOGOUT
# ============================================================
@app.route("/api/admin/logout", methods=["POST"])
def admin_logout():
    if 'admin_id' in session:
        del session['admin_id']
    if 'admin_name' in session:
        del session['admin_name']
    
    return jsonify({"message": "Logged out successfully"}), 200


# ============================================================
#                    CHECK ADMIN AUTH
# ============================================================
@app.route("/api/admin/check-auth", methods=["GET"])
def check_admin_auth():
    # First check session (server-side cookie-based auth)
    if 'admin_id' in session:
        return jsonify({
            "authenticated": True,
            "admin_id": session.get('admin_id'),
            "name": session.get('admin_name'),
            "auth_method": "session"
        }), 200
    
    # Fall back to token-based auth (client-side token sent in Authorization header)
    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Bearer '):
        token = auth_header[7:]  # Remove 'Bearer ' prefix
        token_data = verify_admin_token(token)
        
        if token_data and 'admin_id' in token_data:
            return jsonify({
                "authenticated": True,
                "admin_id": token_data.get('admin_id'),
                "name": token_data.get('admin_name'),
                "auth_method": "token"
            }), 200
    
    return jsonify({"authenticated": False}), 401


# ============================================================
#                    ADMIN STATISTICS (admin-filtered)
# ============================================================
@app.route("/api/admin/statistics", methods=["GET"])
def admin_statistics():
    """Get statistics for logged-in admin dashboard (filtered by admin_id)"""
    try:
        # Get admin_id from session or token
        admin_id = session.get('admin_id')
        print(f"\n=== Admin Statistics Request ===")
        print(f"Session admin_id: {admin_id}")
        
        if not admin_id:
            # Try token auth
            auth_header = request.headers.get('Authorization', '')
            print(f"No session admin_id, checking token: {auth_header[:30] if auth_header else 'NO TOKEN'}")
            if auth_header.startswith('Bearer '):
                token = auth_header[7:]
                token_data = verify_admin_token(token)
                if token_data:
                    admin_id = token_data.get('admin_id')
                    print(f"✓ Token auth successful, admin_id: {admin_id}")
        
        if not admin_id:
            print("✗ No admin_id found, returning 401")
            return jsonify({"error": "Admin not authenticated"}), 401
        
        db = get_db()
        cursor = db.cursor()
        
        # Count elections created by this admin
        cursor.execute("SELECT COUNT(*) FROM election WHERE admin_id=%s", (admin_id,))
        total_elections = cursor.fetchone()[0]
        print(f"Total elections for admin {admin_id}: {total_elections}")
        
        # Count candidates under elections created by this admin
        cursor.execute("""
            SELECT COUNT(*) FROM candidate c
            WHERE c.election_id IN (
                SELECT election_id FROM election WHERE admin_id=%s
            )
        """, (admin_id,))
        total_candidates = cursor.fetchone()[0]
        print(f"Total candidates: {total_candidates}")
        
        # Count voters assigned to this admin
        cursor.execute("SELECT COUNT(*) FROM voter WHERE admin_id=%s", (admin_id,))
        total_voters = cursor.fetchone()[0]
        print(f"Total voters: {total_voters}")
        
        # Count votes in elections created by this admin
        cursor.execute("""
            SELECT COUNT(*) FROM vote v
            WHERE v.election_id IN (
                SELECT election_id FROM election WHERE admin_id=%s
            )
        """, (admin_id,))
        total_votes = cursor.fetchone()[0]
        print(f"Total votes: {total_votes}")
        
        cursor.close()
        db.close()
        
        print("✓ Statistics retrieved successfully")
        return jsonify({
            "total_elections": total_elections,
            "total_candidates": total_candidates,
            "total_voters": total_voters,
            "total_votes": total_votes
        }), 200
        
    except Exception as e:
        print(f"✗ Error fetching statistics: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "Failed to fetch statistics"}), 500


# ============================================================
#            ADMIN ELECTIONS LIST (admin-filtered)
# ============================================================
@app.route("/api/admin/elections", methods=["GET"])
def admin_elections():
    """Get list of elections created by logged-in admin"""
    try:
        admin_id = session.get('admin_id')
        print(f"\n--- Admin Elections Request ---")
        print(f"Session admin_id: {admin_id}")
        
        if not admin_id:
            auth_header = request.headers.get('Authorization', '')
            print(f"Trying token auth: {auth_header[:20] if auth_header else 'NO TOKEN'}")
            if auth_header.startswith('Bearer '):
                token = auth_header[7:]
                token_data = verify_admin_token(token)
                if token_data:
                    admin_id = token_data.get('admin_id')
                    print(f"Token auth successful, admin_id: {admin_id}")
        
        if not admin_id:
            print("✗ No admin_id found, returning 401")
            return jsonify({"error": "Admin not authenticated"}), 401
        
        print(f"Fetching elections for admin_id={admin_id}")
        db = get_db()
        cursor = db.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT election_id, title, status, start_time, end_time, created_at
            FROM election
            WHERE admin_id=%s
            ORDER BY created_at DESC
        """, (admin_id,))
        
        raw_elections = cursor.fetchall()
        print(f"Found {len(raw_elections)} elections")
        
        cursor.close()
        db.close()
        
        # Convert to proper format with ISO datetime strings
        elections_list = []
        for election in raw_elections:
            try:
                election_dict = {
                    'id': election.get('election_id'),
                    'title': election.get('title'),
                    'status': election.get('status'),
                    'start_time': election.get('start_time').isoformat() if election.get('start_time') else None,
                    'end_time': election.get('end_time').isoformat() if election.get('end_time') else None,
                    'created_at': election.get('created_at').isoformat() if election.get('created_at') else None
                }
                elections_list.append(election_dict)
                print(f"  ✓ Election {election_dict['id']}: {election_dict['title']}")
            except Exception as convert_err:
                print(f"  ✗ Error converting election: {str(convert_err)}")
                raise
        
        print(f"✓ Returning {len(elections_list)} elections")
        # Return wrapped in object to match frontend expectations
        return jsonify({"elections": elections_list}), 200
        
    except Exception as e:
        print(f"✗ Error in admin_elections: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Failed to fetch elections: {str(e)}"}), 500


# ============================================================
#           ADMIN CANDIDATES LIST (admin-filtered)
# ============================================================
@app.route("/api/admin/candidates", methods=["GET"])
def admin_candidates():
    """Get candidates grouped by election for logged-in admin"""
    try:
        admin_id = session.get('admin_id')
        if not admin_id:
            auth_header = request.headers.get('Authorization', '')
            if auth_header.startswith('Bearer '):
                token = auth_header[7:]
                token_data = verify_admin_token(token)
                if token_data:
                    admin_id = token_data.get('admin_id')
        
        if not admin_id:
            return jsonify({"error": "Admin not authenticated"}), 401
        
        db = get_db()
        cursor = db.cursor(dictionary=True)
        
        # Get elections for this admin
        cursor.execute("""
            SELECT election_id, title
            FROM election
            WHERE admin_id=%s
            ORDER BY election_id DESC
        """, (admin_id,))
        
        elections = cursor.fetchall()
        
        # Get candidates for each election
        result = []
        for election in elections:
            cursor.execute("""
                SELECT candidate_id, name, description
                FROM candidate
                WHERE election_id=%s
                ORDER BY candidate_id
            """, (election['election_id'],))
            
            candidates = cursor.fetchall()
            result.append({
                "election_id": election['election_id'],
                "election_title": election['title'],
                "candidates": candidates
            })
        
        cursor.close()
        db.close()
        
        return jsonify({"elections": result}), 200
        
    except Exception as e:
        print(f"Error fetching candidates: {str(e)}")
        return jsonify({"error": "Failed to fetch candidates"}), 500


# ============================================================
#            ADMIN VOTERS LIST (admin-filtered)
# ============================================================
@app.route("/api/admin/voters", methods=["GET"])
def admin_voters():
    """Get voters registered under logged-in admin"""
    try:
        admin_id = session.get('admin_id')
        if not admin_id:
            auth_header = request.headers.get('Authorization', '')
            if auth_header.startswith('Bearer '):
                token = auth_header[7:]
                token_data = verify_admin_token(token)
                if token_data:
                    admin_id = token_data.get('admin_id')
        
        if not admin_id:
            return jsonify({"error": "Admin not authenticated"}), 401
        
        db = get_db()
        cursor = db.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT voter_id, voter_code, first_name, last_name, email, age, address
            FROM voter
            WHERE admin_id=%s
            ORDER BY voter_id DESC
        """, (admin_id,))
        
        voters = cursor.fetchall()
        cursor.close()
        db.close()
        
        return jsonify({"voters": voters}), 200
        
    except Exception as e:
        print(f"Error fetching voters: {str(e)}")
        return jsonify({"error": "Failed to fetch voters"}), 500


# ============================================================
#           ADMIN VOTES CAST LIST (admin-filtered)
# ============================================================
@app.route("/api/admin/votes-cast", methods=["GET"])
def admin_votes_cast():
    """Get list of voters who have voted in admin's elections (without showing who they voted for)"""
    try:
        admin_id = session.get('admin_id')
        if not admin_id:
            auth_header = request.headers.get('Authorization', '')
            if auth_header.startswith('Bearer '):
                token = auth_header[7:]
                token_data = verify_admin_token(token)
                if token_data:
                    admin_id = token_data.get('admin_id')
        
        if not admin_id:
            return jsonify({"error": "Admin not authenticated"}), 401
        
        db = get_db()
        cursor = db.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT DISTINCT v.voter_id, vo.first_name, vo.last_name, vo.email, 
                   e.election_id, e.title
            FROM vote v
            JOIN voter vo ON v.voter_id = vo.voter_id
            JOIN election e ON v.election_id = e.election_id
            WHERE e.admin_id=%s
            ORDER BY v.voter_id, e.election_id
        """, (admin_id,))
        
        votes = cursor.fetchall()
        cursor.close()
        db.close()
        
        return jsonify({"votes": votes}), 200
        
    except Exception as e:
        print(f"Error fetching votes: {str(e)}")
        return jsonify({"error": "Failed to fetch votes"}), 500


# ============================================================
#                    RUN SERVER
# ============================================================
if __name__ == "__main__":
    app.run(debug=False, host='127.0.0.1', port=5000)

