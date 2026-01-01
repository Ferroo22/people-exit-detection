from fastapi import APIRouter
from datetime import datetime, timezone

from ..services.firestore import get_devices

router = APIRouter()

@router.get("/devices")
def list_devices():
    devices = get_devices()
    response = []

    for d in devices:
        camera_connected = d.get("camera_connected", False)

        response.append({
            "device_id": d["device_id"],
            "status": "ONLINE" if camera_connected else "OFFLINE",
            "version": d.get("app_version"),
            "local_ip": d.get("local_ip"),
        })

    return response
