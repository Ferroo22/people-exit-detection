import os
import cv2
import numpy as np
import onnxruntime as ort


class OnnxPersonDetector:
    def __init__(
        self,
        model_path="inference/models/yolov8n.onnx",
        input_size=640,
        conf_threshold=0.4,
        iou_threshold=0.5,
    ):
        base_dir = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )
        full_model_path = os.path.join(base_dir, model_path)

        print("Loading ONNX model from:", full_model_path)
        print("Model exists:", os.path.exists(full_model_path))

        if not os.path.exists(full_model_path):
            raise FileNotFoundError(f"Model not found: {full_model_path}")

        self.input_size = input_size
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold

        self.session = ort.InferenceSession(
            full_model_path,
            providers=["CPUExecutionProvider"]
        )

        self.input_name = self.session.get_inputs()[0].name
        self.output_name = self.session.get_outputs()[0].name

    def detect(self, frame):
        try:
            h, w = frame.shape[:2]

            img = cv2.resize(frame, (self.input_size, self.input_size))
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img = img.astype(np.float32) / 255.0
            img = np.transpose(img, (2, 0, 1))
            img = np.expand_dims(img, axis=0)

            output = self.session.run(
                [self.output_name],
                {self.input_name: img}
            )[0]

            preds = np.squeeze(output)

            boxes = []
            confidences = []

            for i in range(preds.shape[1]):
                row = preds[:, i]
                scores = row[4:]
                class_id = np.argmax(scores)
                confidence = scores[class_id]

                if class_id != 0 or confidence < self.conf_threshold:
                    continue

                x, y, bw, bh = row[:4]
                x1 = int((x - bw / 2) * w / self.input_size)
                y1 = int((y - bh / 2) * h / self.input_size)
                x2 = int((x + bw / 2) * w / self.input_size)
                y2 = int((y + bh / 2) * h / self.input_size)

                boxes.append([x1, y1, x2 - x1, y2 - y1])
                confidences.append(float(confidence))

            idxs = cv2.dnn.NMSBoxes(
                boxes, confidences,
                self.conf_threshold,
                self.iou_threshold
            )

            results = []
            if len(idxs) > 0:
                if isinstance(idxs[0], (list, tuple)):
                    idxs = [i[0] for i in idxs]

                for i in idxs:
                    x, y, bw, bh = boxes[i]
                    results.append((x, y, x + bw, y + bh, confidences[i]))

            return results

        except Exception as e:
            print("Detector error:", e)
            return []
