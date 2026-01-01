import time
import cv2


class SnapshotManager:
    def __init__(self, uploader):
        self.uploader = uploader
        self._snapshotted = set()
        self._snapshot_paths = {}

    def maybe_snapshot(self, frame, tracks, stable_ids):
        timestamp = time.strftime("%Y%m%d_%H%M%S")

        for pid, (x1, y1, x2, y2) in tracks.items():
            if pid not in stable_ids or pid in self._snapshot_paths:
                continue

            crop = frame[y1:y2, x1:x2]
            if crop.size == 0:
                continue

            ok, buffer = cv2.imencode(
                ".jpg",
                crop,
                [cv2.IMWRITE_JPEG_QUALITY, 85]
            )
            if not ok:
                continue

            filename = f"person_{pid}_{timestamp}.jpg"
            snapshot_path = self.uploader.enqueue(
                buffer.tobytes(),
                filename
            )

            self._snapshotted.add(pid)
            self._snapshot_paths[pid] = snapshot_path

            print(f"[SNAPSHOT] Enqueued {filename}")

    def consume_snapshot(self, pid):
        self._snapshotted.discard(pid)
        return self._snapshot_paths.pop(pid, None)
