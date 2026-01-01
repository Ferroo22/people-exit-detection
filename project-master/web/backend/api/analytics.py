from fastapi import APIRouter, Query
from datetime import datetime
from typing import Optional

from ..services.firestore import get_exits
from ..services.aggregation import exits_per_hour
from ..services.storage import generate_signed_url

router = APIRouter(prefix="/analytics", tags=["analytics"])
BUCKET_NAME = "people-exit-snapshots-people-exit-detection"

@router.get("/exits/hourly")
def exits_hourly(
    device_id: Optional[str] = None,
    start: Optional[datetime] = Query(None),
    end: Optional[datetime] = Query(None),
):
    events = get_exits(
        device_id=device_id,
        start=start,
        end=end
    )

    return exits_per_hour(events)


@router.get("/exits")
def list_exits():
    exits = get_exits()

    response = []
    for e in exits:
        snapshot_url = None

        if e.get("snapshot_path"):
            snapshot_url = generate_signed_url(
                BUCKET_NAME,
                e["snapshot_path"]
            )

        response.append({
            "event_id": e["event_id"],
            "device_id": e["device_id"],
            "person_id": e["person_id"],
            "exit_time": e["exit_time"],
            "snapshot_url": snapshot_url
        })

    return response

