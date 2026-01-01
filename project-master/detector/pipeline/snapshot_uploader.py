import time
import threading
from queue import Queue, Empty
from google.cloud import storage


class SnapshotUploader:
    def __init__(self, bucket_name, device_id):
        self.bucket_name = bucket_name
        self.device_id = device_id

        self.queue = Queue()
        self._running = True

        self._client = None
        self._bucket = None

        threading.Thread(target=self._worker, daemon=True).start()

    def _get_bucket(self):
        if self._bucket is not None:
            return self._bucket

        client = storage.Client()
        self._client = client
        self._bucket = client.bucket(self.bucket_name)
        return self._bucket

    def enqueue(self, image_bytes: bytes, filename: str):
        """
        filename MUST be a bare filename (e.g. person_1_xxx.jpg)
        """
        object_path = f"snapshots/{self.device_id}/{filename}"
        self.queue.put((image_bytes, object_path))
        return object_path

    def shutdown(self):
        self._running = False

    def _worker(self):
        while self._running:
            try:
                image_bytes, object_path = self.queue.get(timeout=1)
            except Empty:
                continue

            try:
                bucket = self._get_bucket()
                blob = bucket.blob(object_path)
                blob.upload_from_string(
                    image_bytes,
                    content_type="image/jpeg"
                )
                print(f"[UPLOADED] {object_path}")

            except Exception as e:
                print(f"[UPLOAD ERROR] {e}")
                time.sleep(2)
                self.queue.put((image_bytes, object_path))

            finally:
                self.queue.task_done()
