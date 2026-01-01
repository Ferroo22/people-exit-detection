import json
import time
import os
from google.cloud import pubsub_v1
from storage.local_db import LocalDB

# CONFIG
PROJECT_ID = "people-exit-detection"
TOPIC_ID = "person-exits"
POLL_INTERVAL_SECONDS = 5

DEVICE_ID = os.getenv("DEVICE_ID", "edge-001")

_publisher = None


def get_publisher():
    global _publisher
    if _publisher is None:
        _publisher = pubsub_v1.PublisherClient()
    return _publisher



# LOCAL DB
db = LocalDB()

# SYNC LOOP
def sync_loop():
    
    # PUBSUB SETUP
    publisher = pubsub_v1.PublisherClient()
    topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)
    print("GCP Sync Worker started")
    print(f"Publishing to topic: {topic_path}")
    print(f"Device ID: {DEVICE_ID}")

    while True:
        exits = db.get_unsynced()

        if exits:
            print(f"Found {len(exits)} unsynced exit(s)")

        for exit_id, person_id, timestamp, snapshot_path in exits:
            payload = {
                "event_id": f"exit_{exit_id}",
                "device_id": DEVICE_ID,
                "person_id": person_id,
                "exit_time": timestamp,
                "snapshot_path": snapshot_path,
                "source": "edge-device"
            }

            try:
                future = publisher.publish(
                    topic_path,
                    json.dumps(payload).encode("utf-8")
                )

                # Block until Pub/Sub confirms receipt
                future.result()

                db.mark_synced(exit_id)
                print(f"Synced exit {exit_id} → Pub/Sub")

            except Exception as e:
                print(f"Failed to sync exit {exit_id}: {e}")

        time.sleep(POLL_INTERVAL_SECONDS)

