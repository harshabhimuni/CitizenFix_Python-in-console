"""
CitizenFix – Web Server (Simplified Edition)
============================================
Lightweight Python HTTP Server for index.html & REST APIs.
"""

import http.server
import socketserver
import json
import urllib.parse
import os
import sys
import database

# Fix Windows console UTF-8 output
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

PORT = 8000


class CitizenFixRequestHandler(http.server.BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {self.command} {self.path}")

    # Helper: Send JSON response
    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    # Helper: Send file response
    def send_file(self, filepath, content_type='text/html; charset=utf-8'):
        if os.path.isfile(filepath):
            with open(filepath, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        else:
            self.send_error(404, f"File {filepath} not found")

    def do_OPTIONS(self):
        self.send_json({}, 200)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        # 1. Serve Frontend HTML & Static Files
        if path in ['/', '/index.html']:
            self.send_file('index.html')
            return

        filepath = urllib.parse.unquote(path.lstrip('/'))
        if filepath and os.path.isfile(filepath) and not filepath.endswith(('.py', '.db')):
            mimes = {
                '.html': 'text/html; charset=utf-8',
                '.css': 'text/css',
                '.js': 'application/javascript',
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.svg': 'image/svg+xml'
            }
            self.send_file(filepath, mimes.get(os.path.splitext(filepath)[1].lower(), 'application/octet-stream'))
            return

        # 2. API: Get Complaints
        if path == '/api/complaints':
            user_id = query.get('user_id', [None])[0]
            status = query.get('status', [None])[0]

            if user_id:
                try:
                    data = database.get_user_complaints(int(user_id))
                except ValueError:
                    data = []
            else:
                data = database.get_all_complaints(status)

            self.send_json({"success": True, "complaints": data})
            return

        # 3. API: Analytics
        if path == '/api/analytics':
            self.send_json({"success": True, "analytics": database.get_analytics_summary()})
            return

        self.send_error(404, "Page Not Found")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        # Read JSON body
        length = int(self.headers.get('Content-Length', 0))
        raw_body = self.rfile.read(length) if length > 0 else b'{}'
        try:
            body = json.loads(raw_body.decode('utf-8'))
        except json.JSONDecodeError:
            self.send_json({"success": False, "message": "Invalid JSON"}, 400)
            return

        # API: Login
        if path == '/api/login':
            user = database.login_user(body.get('email', ''), body.get('password', ''))
            if user:
                self.send_json({"success": True, "user": user})
            else:
                self.send_json({"success": False, "message": "Invalid email or password"}, 401)
            return

        # API: Register
        if path == '/api/register':
            success, msg = database.register_user(
                body.get('name', ''), body.get('email', ''), 
                body.get('password', ''), body.get('role', 'citizen')
            )
            self.send_json({"success": success, "message": msg}, 200 if success else 400)
            return

        # API: Submit Complaint
        if path == '/api/complaints':
            u_id = body.get('user_id')
            desc = body.get('description', '')
            if not u_id or not desc:
                self.send_json({"success": False, "message": "User ID and description required"}, 400)
                return

            c_id = database.create_complaint(
                u_id, body.get('category', 'Other'), desc, 
                body.get('location', 'Unspecified'), body.get('priority', 'Medium')
            )
            self.send_json({"success": True, "message": f"Complaint #{c_id} created successfully!", "complaint_id": c_id})
            return

        # API: Update Complaint Status (Officer)
        if path == '/api/update-status':
            c_id = body.get('complaint_id')
            status = body.get('status')
            if not c_id or not status:
                self.send_json({"success": False, "message": "Complaint ID and status required"}, 400)
                return

            database.update_complaint_status(c_id, status, body.get('resolution_notes', ''))
            self.send_json({"success": True, "message": f"Complaint #{c_id} status updated to {status}"})
            return

        # API: Feedback
        if path == '/api/feedback':
            c_id = body.get('complaint_id')
            rating = body.get('rating')
            if not c_id or not rating:
                self.send_json({"success": False, "message": "Complaint ID and rating required"}, 400)
                return

            success, msg = database.add_feedback(c_id, int(rating), body.get('comment', ''))
            self.send_json({"success": success, "message": msg}, 200 if success else 400)
            return

        self.send_error(404, "Endpoint Not Found")


def run_server(port=PORT):
    database.init_db()
    database.seed_default_data()

    socketserver.TCPServer.allow_reuse_address = True
    
    # Try finding an open port starting from `port`
    current_port = port
    httpd = None
    for _ in range(10):
        try:
            httpd = socketserver.TCPServer(("", current_port), CitizenFixRequestHandler)
            break
        except OSError:
            current_port += 1

    if not httpd:
        print("[Error] All ports in range busy.")
        return

    print("=" * 60)
    print(f"🚀 CitizenFix Server running at: http://localhost:{current_port}")
    print("=" * 60)
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        httpd.server_close()


if __name__ == "__main__":
    run_server()
