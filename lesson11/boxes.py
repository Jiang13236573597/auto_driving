"""Geometry utilities for axis-aligned boxes in xyxy convention."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Detection:
    xyxy: tuple
    score: float
    class_id: int


def iou(first, second):
    ax0, ay0, ax1, ay1 = first
    bx0, by0, bx1, by1 = second
    overlap = max(0, min(ax1, bx1) - max(ax0, bx0)) * max(0, min(ay1, by1) - max(ay0, by0))
    area_a = max(0, ax1 - ax0) * max(0, ay1 - ay0)
    area_b = max(0, bx1 - bx0) * max(0, by1 - by0)
    union = area_a + area_b - overlap
    return overlap / union if union else 0.0


def nms(detections, threshold=0.45):
    selected = []
    for candidate in sorted(detections, key=lambda item: item.score, reverse=True):
        if any(candidate.class_id == previous.class_id and
               iou(candidate.xyxy, previous.xyxy) > threshold for previous in selected):
            continue
        selected.append(candidate)
    return selected


def letterbox_geometry(width, height, size):
    ratio = min(size / width, size / height)
    scaled_w, scaled_h = round(width * ratio), round(height * ratio)
    if min(scaled_w, scaled_h) < 1:
        raise ValueError("Image aspect ratio too large for target size")
    return scaled_w / width, scaled_h / height, (size - scaled_w) // 2, (size - scaled_h) // 2


def restore_box(box, width, height, geometry):
    sx, sy, left, top = geometry
    x0, y0, x1, y1 = box
    return (max(0, min(width, (x0 - left) / sx)),
            max(0, min(height, (y0 - top) / sy)),
            max(0, min(width, (x1 - left) / sx)),
            max(0, min(height, (y1 - top) / sy)))
