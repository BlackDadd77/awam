import os
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import datetime


def run_multiplier_pipeline(payload):
    import requests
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
    def _send_json(self, code, data):
        out = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def do_GET(self):
        if self.path == "/api/health":
            self._send_json(200, {
                "system": "AWAM",
                "status": "online",
                "engine": "AWAM CORE"
            })
        else:
            self._send_json(200, {"message": "AWAM Online"})

    def do_POST(self):
        if self.path == "/api/webhook":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body)
            except Exception:
                data = {}

            print(f"[AWAM] Webhook terima: {data}", flush=True)
            result = run_multiplier_pipeline(data)
            self._send_json(200, result)
        else:
            self._send_json(404, {"error": "Not Found"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5088))
    print(f"AWAM ADMIN STUDIO ONLINE :{port}", flush=True)
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    server.serve_forever()
