#!/usr/bin/env python3
"""Test script to verify Flask-Mail configuration"""

from flask import Flask
from flask_mail import Mail, Message
import sys

app = Flask(__name__)

# Email Configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'pullatsafvan641@gmail.com'
app.config['MAIL_PASSWORD'] = 'cnks bjsh ratv jgyc'
app.config['MAIL_DEFAULT_SENDER'] = 'pullatsafvan641@gmail.com'

mail = Mail(app)

def test_email():
    """Test sending an email"""
    try:
        print("Testing email configuration...")
        print(f"MAIL_SERVER: {app.config['MAIL_SERVER']}")
        print(f"MAIL_PORT: {app.config['MAIL_PORT']}")
        print(f"MAIL_USERNAME: {app.config['MAIL_USERNAME']}")
        print(f"MAIL_USE_TLS: {app.config['MAIL_USE_TLS']}")
        print()
        
        with app.app_context():
            msg = Message(
                subject='SecureVote - Test Email',
                recipients=['pullatsafvan641@gmail.com'],
                html='<h2>Test Email</h2><p>This is a test email from SecureVote.</p>'
            )
            
            print("Attempting to send test email...")
            mail.send(msg)
            print("✓ Test email sent successfully!")
            return True
        
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = test_email()
    sys.exit(0 if success else 1)
