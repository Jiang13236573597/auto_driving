"""Input and raw output of a static COCO YOLOv8 detection graph, batch 1."""
from pathlib import Path
import sys

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson11"))
from boxes import Detection, letterbox_geometry, nms, restore_box


def preprocess(image, size=640):
    height, width = image.shape[:2]
    sx, sy, left, top = geometry = letterbox_geometry(width, height, size)
    scaled = cv2.resize(image, (round(width * sx), round(height * sy)))
    canvas = np.full((size, size, 3), 114, np.uint8)
    scaled_h, scaled_w = scaled.shape[:2]
    canvas[top:top + scaled_h, left:left + scaled_w] = scaled
    rgb = cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)
    tensor = np.ascontiguousarray(rgb.transpose(2, 0, 1)[None], dtype=np.float32) / 255
    return tensor, geometry


def decode(raw, image_shape, geometry, threshold=0.25):
    if raw.ndim != 3 or raw.shape[:2] != (1, 84):
        raise ValueError(f"Expected raw COCO YOLOv8 [1,84,N]; got {raw.shape}")
    rows = raw[0].T
    classes = rows[:, 4:].argmax(axis=1)
    scores = rows[np.arange(len(rows)), 4 + classes]
    height, width = image_shape[:2]
    detections = []
    for i in np.flatnonzero(scores >= threshold):
        x, y, w, h = rows[i, :4]
        box = restore_box((x - w / 2, y - h / 2, x + w / 2, y + h / 2),
                          width, height, geometry)
        if box[2] > box[0] and box[3] > box[1]:
            detections.append(Detection(tuple(map(float, box)), float(scores[i]), int(classes[i])))
    return nms(detections)
