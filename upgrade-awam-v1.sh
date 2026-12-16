#!/data/data/com.termux/files/usr/bin/bash
set -e

cd "$HOME/awam"

mkdir -p core api config storage logs run scripts

# Core engine
cat > core/engine.py <<'PY'
import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent.parent

def status():
    return {
        "system": "AWAM",
        "version": "1.0.0",
        "engine": "AWAM CORE",
        "status": "online",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

def metrics():
    return {
        "system": "AWAM",
        "storage": "local",
        "runtime": "Python",
        "platform": "Termux/Linux"
    }
PY

# Main API server
cat > server.py <<'PY'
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
PY

touch core/__init__.py

# Start script
cat > scripts/start.sh <<'SH'
#!/data/data/com.termux/files/usr/bin/bash
set -e
cd "$HOME/awam"

if [ -f run/server.pid ] &&
   kill -0 "$(cat run/server.pid)" 2>/dev/null; then
    echo "AWAM already running."
    exit 0
fi

nohup python -u server.py > logs/server.log 2>&1 &
echo $! > run/server.pid
sleep 2

if curl -fsS http://127.0.0.1:5088/api/health; then
    echo
    echo "AWAM CORE ONLINE"
else
    echo "Server failed. Check logs/server.log"
    exit 1
fi
SH

chmod +x scripts/start.sh

# Git save and publish
git add .
git commit -m "Upgrade AWAM V1 Core Engine" || true
git push origin main

# Start
bash scripts/start.sh

echo
echo "AWAM V1 INSTALLATION COMPLETE"
