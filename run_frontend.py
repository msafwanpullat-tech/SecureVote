#!/usr/bin/env python3
"""
Simple HTTP server to serve the frontend HTML files
Run this alongside the Flask backend to serve the UI
"""

import http.server
import socketserver
import os
from pathlib import Path

PORT = 8000
HANDLER = http.server.SimpleHTTPRequestHandler

# Change to the directory containing HTML files
os.chdir(os.path.dirname(os.path.abspath(__file__)))

try:
    with socketserver.TCPServer(("", PORT), HANDLER) as httpd:
        print(f"✅ Frontend server running on http://localhost:{PORT}")
        print(f"📁 Serving files from: {os.getcwd()}")
        print(f"🔗 Open in browser: http://localhost:{PORT}/index.html")
        print(f"\n⚠️  Make sure the Flask backend is running on http://localhost:5000")
        print(f"   Run: python backend/app.py\n")
        print("Press CTRL+C to stop the server")
        httpd.serve_forever()
except KeyboardInterrupt:
    print("\n✅ Server stopped")
except OSError as e:
    print(f"❌ Error: {e}")
    print(f"   Port {PORT} might be in use. Try a different port:")
    print(f"   python -m http.server 9000")
