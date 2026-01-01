
def iou(boxA, boxB):
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])

    interW = max(0, xB - xA)
    interH = max(0, yB - yA)
    interArea = interW * interH

    boxAArea = (boxA[2] - boxA[0]) * (boxA[3] - boxA[1])
    boxBArea = (boxB[2] - boxB[0]) * (boxB[3] - boxB[1])

    union = boxAArea + boxBArea - interArea
    if union == 0:
        return 0

    return interArea / union


class BBoxTracker:
    def __init__(self, iou_threshold=0.3, max_missing=30):
        self.next_id = 0
        self.tracks = {}      # id -> bbox
        self.missing = {}    # id -> frames missing

        self.iou_threshold = iou_threshold
        self.max_missing = max_missing

    def update(self, detections):
        exited = []
        updated_tracks = {}
        matched_ids = set()

        for det in detections:
            best_iou = 0
            best_id = None

            for track_id, track_box in self.tracks.items():
                score = iou(det, track_box)
                if score > best_iou:
                    best_iou = score
                    best_id = track_id

            if best_iou >= self.iou_threshold and best_id not in matched_ids:
                updated_tracks[best_id] = det
                self.missing[best_id] = 0
                matched_ids.add(best_id)
            else:
                new_id = self.next_id
                self.next_id += 1
                updated_tracks[new_id] = det
                self.missing[new_id] = 0
                matched_ids.add(new_id)

        for track_id in list(self.tracks.keys()):
            if track_id not in matched_ids:
                self.missing[track_id] += 1
                if self.missing[track_id] > self.max_missing:
                    exited.append(track_id)
                    del self.missing[track_id]
                else:
                    updated_tracks[track_id] = self.tracks[track_id]

        self.tracks = updated_tracks
        return self.tracks, exited
