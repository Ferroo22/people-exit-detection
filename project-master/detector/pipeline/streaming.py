import cv2
import time
import threading
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import uvicorn


class MJPEGStreamer:
    def __init__(self, host="0.0.0.0", port=9000, jpeg_quality=70, max_fps=20):
        self.host = host
        self.port = port
        self.jpeg_quality = jpeg_quality
        self.frame_interval = 1.0 / max_fps

        self._frame = None
        self._lock = threading.Lock()

        self.app = FastAPI()

        @self.app.get("/video")
        def video():
            return StreamingResponse(
                self._generator(),
                media_type="multipart/x-mixed-replace; boundary=frame"
            )

    def update_frame(self, frame):
        """Called by the pipeline after drawing boxes."""
        with self._lock:
            self._frame = frame

    def start(self):
        threading.Thread(
            target=self._run_server,
            daemon=True
        ).start()

    def _run_server(self):
        uvicorn.run(
            self.app,
            host=self.host,
            port=self.port,
            log_level="warning"
        )

    def _generator(self):
        last_sent = 0

        while True:
            now = time.time()
            if now - last_sent < self.frame_interval:
                time.sleep(0.001)
                continue
            last_sent = now

            with self._lock:
                frame = self._frame

            if frame is None:
                time.sleep(0.05)
                continue

            ok, buffer = cv2.imencode(
                ".jpg",
                frame,
                [cv2.IMWRITE_JPEG_QUALITY, self.jpeg_quality]
            )

            if not ok:
                continue

            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n"
                + buffer.tobytes()
                + b"\r\n"
            )
