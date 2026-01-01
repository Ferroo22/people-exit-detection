import os
import json


STABLE_FRAMES = int(os.getenv("STABLE_FRAMES", "20"))
MAX_MISSING_FRAMES = int(os.getenv("MAX_MISSING_FRAMES", "30"))
EDGE_MARGIN = int(os.getenv("EDGE_MARGIN", "40"))

INFER_INTERVAL = float(os.getenv("INFER_INTERVAL", "0.2"))
DISPLAY_WIDTH = int(os.getenv("DISPLAY_WIDTH", "640"))

SNAPSHOT_JPEG_QUALITY = int(os.getenv("SNAPSHOT_JPEG_QUALITY", "85"))
STREAM_PORT = int(os.getenv("STREAM_PORT", "9000"))


DEVICE_ID = os.getenv("DEVICE_ID", "edge-001")

SNAPSHOT_BUCKET = os.getenv(
    "SNAPSHOT_BUCKET",
    "people-exit-snapshots-people-exit-detection"
)

GCP_PROJECT_ID = os.getenv(
    "GCP_PROJECT_ID",
    "people-exit-detection"
)


def load_config():
    """
    Loads config.json written by cloud sync.
    Returns {} if not present.
    """
    path = os.path.join(os.path.dirname(__file__), "config.json")

    if not os.path.exists(path):
        return {}

    with open(path, "r") as f:
        return json.load(f)
