import os
import json
from datetime import datetime, timezone
from google.cloud import firestore

PROJECT_ID = "people-exit-detection"
COLLECTION = "device_configs"
DOCUMENT = "edge-001"
DEVICE_ID = "edge-001"

LOCAL_CONFIG_PATH = os.path.join(
    os.path.dirname(__file__),
    "..",
    "config",
    "config.json"
)

USER_FIELDS = ["camera_source", "camera_type"]


def load_local():
    if not os.path.exists(LOCAL_CONFIG_PATH):
        return {}
    try:
        with open(LOCAL_CONFIG_PATH, "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}


def write_local_file(cfg): # RENAMED AND MODIFIED
    """Writes the config dictionary to the local file without auto-timestamping."""
    os.makedirs(os.path.dirname(LOCAL_CONFIG_PATH), exist_ok=True)
    with open(LOCAL_CONFIG_PATH, "w") as f:
        json.dump(cfg, f, indent=2)


def sync_config_from_cloud_only():
    print("Starting cloud-authoritative Firestore config sync...")

    db = firestore.Client(project=PROJECT_ID)
    doc_ref = db.collection(COLLECTION).document(DOCUMENT)
    snap = doc_ref.get()

    local = load_local()
    local_version = int(local.get("version", 0) or 0)
    local_user = {k: local.get(k) for k in USER_FIELDS}

    if not snap.exists:
        print("No cloud config found — using local fallback")
        return

    cloud = snap.to_dict()
    cloud_version = int(cloud.get("version", 0) or 0)
    cloud_user = {k: cloud.get(k) for k in USER_FIELDS}

    print(f"LOCAL  v{local_version} {local_user}")
    print(f"CLOUD  v{cloud_version} {cloud_user}")

    # Cloud wins ALWAYS
    if cloud_version != local_version or cloud_user != local_user:
        print("Applying cloud config to local")

        new_local = {
            **cloud_user,
            "version": cloud_version,
            "last_updated_by": cloud.get("last_updated_by", "cloud"),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        write_local_file(new_local)
        print("Local config overwritten from cloud")
        return

    print("Local config already matches cloud")