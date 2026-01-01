import os
import time
from datetime import datetime, timezone
from google.cloud import firestore
from tracker.network_utils import get_local_ip
from detector.config.config import DEVICE_ID

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
HEARTBEAT_INTERVAL = 5  # seconds

def get_db():
    return firestore.Client()


def heartbeat_loop(runtime_state):
    """
    Publishes runtime presence only (NO CONFIG).
    """

    db = firestore.Client()
    
    doc_ref = db.collection("devices").document(DEVICE_ID)

    print(f"Starting heartbeat for device {DEVICE_ID}")

    while True:
        try:
            local_ip = get_local_ip()

            data = {
                "device_id": DEVICE_ID,
                "process_online": True,
                "camera_connected": bool(runtime_state.get("camera_connected", False)),
                "app_version": APP_VERSION,
                "local_ip": local_ip,
                "status": "ONLINE",
                "last_seen": datetime.now(timezone.utc),
            }

            doc_ref.set(data, merge=True)

            print(
                f"[HEARTBEAT] {DEVICE_ID} | "
                f"ip={local_ip} | "
                f"camera_connected={data['camera_connected']}"
            )

        except Exception as e:
            print(f"[HEARTBEAT] Failed: {e}")

        time.sleep(HEARTBEAT_INTERVAL)
