from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import datetime, timezone
import json
from core.engine import status, metrics

class Handler(BaseHTTPRequestHandler):

    def respond(self, data, code=200):
        body = json.dumps(data, indent=2).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/health":
            self.respond(status())
        elif self.path == "/api/v1/status":
            self.respond(status())
        elif self.path == "/api/v1/metrics":
            self.respond(metrics())
        else:
            self.respond({
                "system": "AWAM",
                "message": "Universal System",
                "endpoints": [
                    "/api/health",
                    "/api/v1/status",
                    "/api/v1/metrics"
                ]
            })

    def log_message(self, fmt, *args):
        with open("logs/access.log", "a") as f:
            f.write(fmt % args + "\n")

if __name__ == "__main__":
    server = ThreadingHTTPServer(
        ("127.0.0.1", 5088), Handler
    )
    print("AWAM CORE ENGINE ONLINE :5088", flush=True)
    server.serve_forever()
