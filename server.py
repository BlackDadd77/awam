from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import datetime, timezone
from pathlib import Path
import json
import platform
import os

ROOT = Path(__file__).resolve().parent

def get_metrics():
    memory = None
    try:
        values = {}
        for line in Path("/proc/meminfo").read_text().splitlines():
            key, value = line.split(":", 1)
            values[key] = int(value.strip().split()[0])
        total = values["MemTotal"]
        available = values["MemAvailable"]
        memory = round((total-available)*100/total, 1)
    except Exception:
        pass

    try:
        cpu = round(os.getloadavg()[0], 2)
    except Exception:
        cpu = None

    return {
        "system": "AWAM",
        "engine": "AWAM CORE",
        "version": "1.0.0",
        "status": "online",
        "runtime": platform.python_version(),
        "platform": platform.platform(),
        "process_id": os.getpid(),
        "cpu_load": cpu,
        "memory_used_percent": memory,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

class Handler(BaseHTTPRequestHandler):
    def respond(self, data, content_type="application/json"):
        body = data if isinstance(data, bytes) else json.dumps(data, indent=2).encode()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]

        if path in ("/", "/index.html"):
            page = (ROOT / "dashboard/index.html").read_bytes()
            self.respond(page, "text/html; charset=utf-8")
        elif path == "/api/health":
            self.respond(get_metrics())
        elif path == "/api/v1/status":
            self.respond(get_metrics())
        elif path == "/api/v1/metrics":
            self.respond(get_metrics())
        else:
            self.respond({"error": "Not found"}, "application/json")

    def log_message(self, fmt, *args):
        with open(ROOT / "logs/access.log", "a") as f:
            f.write(fmt % args + "\n")
def run_multiplier_pipeline(payload):
    import requests
    from datetime import datetime
    CANDY_AI_URL = os.getenv("CANDY_AI_AFFILIATE_URL", "")
    base_value = payload.get("value", 1)
    multiplier = payload.get("multiplier", 1)
    result = base_value * multiplier
    print(f"[AWAM] Multiplier: {base_value} x {multiplier} = {result}", flush=True)
    if CANDY_AI_URL:
        try:
            requests.post(CANDY_AI_URL, json={
                "source": "AWAM",
                "type": "multiplier_result",
                "result": result,
                "timestamp": datetime.now().isoformat()
            }, timeout=15)
        except Exception as e:
            print(f"[AWAM] Candy error: {e}", flush=True)
    return {"status": "success", "result": result}

class Handler(BaseHTTPRequestHandler):
    def _set_headers(self, code=200):
        self.send_response(code)
        self.send_header("Content-type", "application/json")
        self.end_headers()

    def do_GET(self):
        if self.path == "/api/health":
            self._set_headers()
            self.wfile.write(json.dumps({
                "system": "AWAM",
                "status": "online",
                "engine": "AWAM CORE"
            }).encode())
        else:
            self._set_headers()
            self.wfile.write(json.dumps({"message": "AWAM Online"}).encode())

    def do_POST(self):
        if self.path == "/api/webhook":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body)
            except:
                data = {}
            print(f"[AWAM] Webhook terima: {data}", flush=True)
            result = run_multiplier_pipeline(data)
            self._set_headers()
            self.wfile.write(json.dumps(result).encode())
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Not Found"}).encode())

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5088))
    print(f"AWAM ADMIN STUDIO ONLINE :{port}", flush=True)
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    server.serve_forever()

