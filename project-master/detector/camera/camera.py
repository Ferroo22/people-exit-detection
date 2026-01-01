import cv2


class Camera:
    def __init__(self, source, rotations=None, mirror=False, flip_vertical=False):
        self.cap = cv2.VideoCapture(source, cv2.CAP_FFMPEG)

        if not self.cap.isOpened():
            raise RuntimeError("Could not open camera")

        # Critical for MJPEG streams
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 0)
        self.cap.set(cv2.CAP_PROP_FPS, 30)

        self.rotations = rotations or []
        self.mirror = mirror
        self.flip_vertical = flip_vertical

    def read(self):
        ret, frame = self.cap.read()
        if not ret:
            return None

        for r in self.rotations:
            frame = cv2.rotate(frame, r)

        if self.mirror:
            frame = cv2.flip(frame, 1)

        if self.flip_vertical:
            frame = cv2.flip(frame, 0)

        return frame

    def release(self):
        self.cap.release()
