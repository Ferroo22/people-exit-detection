import cv2


def resize_keep_ratio(image, width):
    h, w = image.shape[:2]
    ratio = width / w
    return cv2.resize(image, (width, int(h * ratio)), interpolation=cv2.INTER_AREA)


def draw_tracks(frame, tracks, stable_ids):
    for pid, (x1, y1, x2, y2) in tracks.items():
        color = (0, 255, 0) if pid in stable_ids else (0, 165, 255)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        label = f"ID {pid}" + (" (stable)" if pid in stable_ids else "")
        cv2.putText(
            frame,
            label,
            (x1, y1 - 8),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            color,
            2
        )
