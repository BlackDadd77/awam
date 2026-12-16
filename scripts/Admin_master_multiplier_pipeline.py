import os
import json
import time
import requests
from datetime import datetime

# ===================== AWAM CORE =====================
SYSTEM_NAME = "AWAM"
ENGINE = "AWAM CORE"
VERSION = "1.0.0"

CANDY_AI_URL = os.getenv("CANDY_AI_AFFILIATE_URL", "")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")

LOG_PATH = "logs/multiplier.log"

def log(msg):
    now = datetime.now().isoformat()
    line = f"[{now}] {msg}\n"
    print(line, end="")
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line)

def awam_status():
    return {
        "system": SYSTEM_NAME,
        "engine": ENGINE,
        "version": VERSION,
        "status": "online",
        "module": "Admin Master Multiplier Pipeline"
    }

def run_multiplier_pipeline(payload=None):
    log("===== ADMIN MASTER MULTIPLIER PIPELINE MULA =====")

    if payload is None:
        payload = {}

    log(f"Terima data: {json.dumps(payload)}")

    # Proses multiplier
    base_value = payload.get("value", 1)
    multiplier = payload.get("multiplier", 1)
    result = base_value * multiplier

    log(f"Base: {base_value} | Multiplier: {multiplier} | Result: {result}")

    # Hantar ke Candy.ai
    if CANDY_AI_URL:
        try:
            log("Menghantar ke Candy.ai...")
            r = requests.post(
                CANDY_AI_URL,
                json={
                    "source": "AWAM",
                    "type": "multiplier_result",
                    "result": result,
                    "timestamp": datetime.now().isoformat()
                },
                timeout=15
            )
            log(f"Candy.ai response: {r.status_code}")
        except Exception as e:
            log(f"Ralat hantar Candy.ai: {e}")
    else:
        log("CANDY_AI_AFFILIATE_URL belum diset — langkau hantar")

    log("===== PIPELINE SELESAI =====")
    return {
        "status": "success",
        "base": base_value,
        "multiplier": multiplier,
        "result": result
    }

if __name__ == "__main__":
    log("AWAM Multiplier Pipeline dijalankan secara manual")
    run_multiplier_pipeline({
        "value": 100,
        "multiplier": 3
    })
