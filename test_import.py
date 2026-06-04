#!/usr/bin/env python3
import sys
import os

# Add the backend directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

try:
    from app import app
    print("✅ Flask app imported successfully")
    print("✅ App routes:")
    for rule in app.url_map.iter_rules():
        if 'admin/register' in rule.rule:
            print(f"  - {rule.rule} {rule.methods}")
except Exception as e:
    print(f"❌ Error importing app: {e}")
    import traceback
    traceback.print_exc()
