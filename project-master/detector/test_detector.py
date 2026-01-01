import time
import threading
import cv2

from detector.camera.camera import Camera
from detector.camera.camera_manager import (
    camera_manager_loop,
    camera_wait_frame
)

from detector.inference.onnx_person_detector import OnnxPersonDetector
from detector.pipeline.bbox_tracker import BBoxTracker
from storage.local_db import LocalDB

from detector.cloud.firestore_config_client import sync_config_from_cloud_only
from detector.cloud.device_heartbeat import heartbeat_loop
from detector.cloud.gcp_sync_worker import sync_loop

from detector.pipeline.capture import start_capture_loop
from detector.pipeline.processing import process_frame
from detector.pipeline.drawing import draw_tracks
from detector.pipeline.streaming import MJPEGStreamer
from detector.pipeline.snapshots import SnapshotManager
from detector.pipeline.snapshot_uploader import SnapshotUploader

from detector.config.config import (
    load_config,
    DEVICE_ID,
    SNAPSHOT_BUCKET,
    INFER_INTERVAL,
    MAX_MISSING_FRAMES,
    STREAM_PORT,
)


def setup_camera(camera_type, source):
    if camera_type == "front":
        return Camera(
            source,
            rotations=[cv2.ROTATE_90_COUNTERCLOCKWISE],
            mirror=True,
            flip_vertical=False
        )
    if camera_type == "rear":
        return Camera(
            source,
            rotations=[cv2.ROTATE_90_CLOCKWISE, cv2.ROTATE_180],
            mirror=True,
            flip_vertical=True
        )
    raise ValueError(camera_type)


def main():
    sync_config_from_cloud_only()
    cloud_cfg = load_config()
    print("Loaded config:", cloud_cfg)

    camera_source = cloud_cfg.get("camera_source", 0)
    camera_type = cloud_cfg.get("camera_type", "front")

    db = LocalDB()

    stop_event = threading.Event()
    runtime_state = {
        "camera_connected": False
    }

    threading.Thread(
        target=heartbeat_loop,
        kwargs={
            "runtime_state": runtime_state
        },
        daemon=True
    ).start()

    threading.Thread(target=sync_loop, daemon=True).start()

    detector = OnnxPersonDetector()
    tracker = BBoxTracker(
        iou_threshold=0.3,
        max_missing=MAX_MISSING_FRAMES
    )

    streamer = MJPEGStreamer(port=STREAM_PORT)
    streamer.start()

    snapshot_uploader = SnapshotUploader(
        bucket_name=SNAPSHOT_BUCKET,
        device_id=DEVICE_ID
    )
    snapshot_manager = SnapshotManager(uploader=snapshot_uploader)

    frame_state = {
        "frame": None,
        "lock": threading.Lock(),
        "running": True,
        "camera_failed": False
    }

    tracking_state = {
        "visible": {},
        "last_boxes": {},
        "stable": set(),
        "snapshot_manager": snapshot_manager
    }

    threading.Thread(
        target=camera_manager_loop,
        args=(
            setup_camera,
            camera_type,
            camera_source,
            frame_state,
            stop_event,
            runtime_state,
            start_capture_loop,
        ),
        daemon=True
    ).start()

    last_infer = 0
    last_frame = None

    try:
        while True:
            if time.time() - last_infer < INFER_INTERVAL:
                time.sleep(0.001)
                continue
            last_infer = time.time()

            with frame_state["lock"]:
                frame = frame_state["frame"]
                frame_state["frame"] = None

            if runtime_state["camera_connected"]:
                if frame is not None:
                    tracks = process_frame(
                        frame,
                        detector,
                        tracker,
                        db,
                        tracking_state,
                        snapshot_manager
                    )

                    draw_tracks(frame, tracks, tracking_state["stable"])

                    snapshot_manager.maybe_snapshot(
                        frame,
                        tracks,
                        tracking_state["stable"]
                    )

                    last_frame = frame
                    streamer.update_frame(frame)

                elif last_frame is not None:
                    # Camera connected but no new frame yet → reuse last frame
                    streamer.update_frame(last_frame)

                else:
                    # Connected but first frame not arrived yet
                    streamer.update_frame(camera_wait_frame())

            else:
                streamer.update_frame(camera_wait_frame())
                time.sleep(0.1)

    except KeyboardInterrupt:
        print("Shutting down...")

    stop_event.set()
    frame_state["running"] = False
    snapshot_uploader.shutdown()


if __name__ == "__main__":
    main()
