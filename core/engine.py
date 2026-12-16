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
