from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from datetime import datetime, timezone

class Handler(BaseHTTPRequestHandler):
    def send_json(self, data):
        body = json.dumps(data, indent=2).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/health":
            self.send_json({
                "system": "AWAM",
                "status": "online",
                "time": datetime.now(timezone.utc).isoformat()
            })
        else:
            self.send_json({
                "system": "AWAM",
                "message": "Universal System Online",
                "api": "/api/health"
            })

    def log_message(self, fmt, *args):
        print(fmt % args, flush=True)

if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 5088), Handler)
    print("AWAM SERVER ONLINE :5088", flush=True)
    server.serve_forever()
