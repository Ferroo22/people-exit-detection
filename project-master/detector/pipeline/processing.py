import time
from detector.config.config import STABLE_FRAMES, EDGE_MARGIN


def near_edge(box, w, h):
    x1, y1, x2, y2 = box
    return (
        x1 < EDGE_MARGIN or
        y1 < EDGE_MARGIN or
        x2 > w - EDGE_MARGIN or
        y2 > h - EDGE_MARGIN
    )


def process_frame(frame, detector, tracker, db, state, snapshot_manager):
    h, w = frame.shape[:2]

    detections = detector.detect(frame)
    boxes = [(x1, y1, x2, y2) for x1, y1, x2, y2, _ in detections]

    tracks, exited_ids = tracker.update(boxes)

    # update tracks
    for pid, box in tracks.items():
        state["visible"][pid] = state["visible"].get(pid, 0) + 1
        state["last_boxes"][pid] = box

        if state["visible"][pid] >= STABLE_FRAMES:
            state["stable"].add(pid)

    # handle exits
    for pid in exited_ids:
        if pid not in state["stable"]:
            state["visible"].pop(pid, None)
            state["last_boxes"].pop(pid, None)
            continue

        box = state["last_boxes"].get(pid)
        if box and near_edge(box, w, h):
            snapshot_path = state["snapshot_manager"].consume_snapshot(pid)

            print(f"[EXIT] Person {pid} at {time.strftime('%H:%M:%S')}")
            db.log_exit(pid, snapshot_path=snapshot_path)

        state["visible"].pop(pid, None)
        state["last_boxes"].pop(pid, None)
        state["stable"].discard(pid)

    return tracks
