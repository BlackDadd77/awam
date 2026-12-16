from datetime import datetime, timezone
import platform
import os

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
        "engine": "CORE",
        "runtime": platform.python_version(),
        "platform": platform.platform(),
        "process_id": os.getpid(),
        "status": "online"
    }
