import base64
import json
from google.cloud import firestore, storage
from datetime import datetime, timezone

def get_db():
    return firestore.Client()

ONLINE_THRESHOLD = 60      # seconds
STALE_THRESHOLD = 180      # seconds

def save_exit(event, context):
    """
    Pub/Sub-triggered Cloud Function.
    Saves exit events to Firestore.
    """

    if "data" not in event:
        print("No data in event")
        return

    try:
        payload = json.loads(
            base64.b64decode(event["data"]).decode("utf-8")
        )
    except Exception as e:
        print(f"Failed to decode payload: {e}")
        return

    event_id = payload.get("event_id")

    if not event_id:
        print("Missing event_id, skipping")
        return

    db = get_db()
    doc_ref = db.collection("exits").document(event_id)

    # Idempotent write: safe on Pub/Sub retries
    if doc_ref.get().exists:
        print(f"Exit {event_id} already exists, skipping")
        return

    doc_ref.set({
        **payload,
        "ingested_at": firestore.SERVER_TIMESTAMP
    })

    print(f"Saved exit {event_id} to Firestore")


def evaluate_device_health(request):
    """
    Scheduled Cloud Function.
    Evaluates device health based on last_seen.
    """
    now = datetime.now(timezone.utc)
    db = get_db()

    devices_ref = db.collection("devices")
    devices = devices_ref.stream()

    updated = 0

    for doc in devices:
        data = doc.to_dict()
        last_seen = data.get("last_seen")

        if not last_seen:
            continue

        delta = (now - last_seen).total_seconds()

        if delta <= ONLINE_THRESHOLD:
            status = "ONLINE"
        elif delta <= STALE_THRESHOLD:
            status = "STALE"
        else:
            status = "OFFLINE"

        if data.get("status") != status:
            doc.reference.update({"status": status})
            updated += 1

    return f"Health check complete. Updated {updated} device(s).", 200


