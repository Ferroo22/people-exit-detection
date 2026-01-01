from datetime import datetime
from google.cloud import firestore
from google.cloud.firestore_v1 import Query
import os 

_db = None

def get_db():
    global _db
    if _db is None:
        _db = firestore.Client()
    return _db


def get_devices():
    db = get_db()
    print("ADC:", os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"))
    print("PROJECT:", os.environ.get("GOOGLE_CLOUD_PROJECT"))
    docs = db.collection("devices").stream()
    return [{**doc.to_dict(), "device_id": doc.id} for doc in docs]


def get_exits(device_id=None, start=None, end=None, limit=10):
    db = get_db()
    query = db.collection("exits")

    if device_id:
        query = query.where("device_id", "==", device_id)

    if start:
        query = query.where("exit_time", ">=", start)

    if end:
        query = query.where("exit_time", "<=", end)

    # ORDER BY newest first
    query = query.order_by("exit_time", direction=Query.DESCENDING)

    # LIMIT results
    query = query.limit(limit)

    docs = query.stream()
    events = []

    for doc in docs:
        data = doc.to_dict()
        ts = data.get("exit_time")

        if isinstance(ts, str):
            data["exit_time"] = datetime.fromisoformat(ts)
        elif isinstance(ts, datetime):
            pass
        else:
            continue

        events.append(data)

    return events