#!/usr/bin/env python3
"""Simple HTTP server to serve frontend files"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import os
import sys

class MyHTTPRequestHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        # Add CORS headers
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

if __name__ == '__main__':
    os.chdir('c:\\safvan\\online-voting-system')  # Change to frontend directory
    server = HTTPServer(('127.0.0.1', 5500), MyHTTPRequestHandler)
    print("Frontend server running on http://127.0.0.1:5500")
    print("Open http://127.0.0.1:5500/test_registration.html in your browser")
    server.serve_forever()
