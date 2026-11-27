"""Small generated road fixture and common video input for lessons 2–16."""
from pathlib import Path

import cv2
import numpy as np


def source_quad(width, height):
    return np.float32([
        [0.42 * width, 0.42 * height],
        [0.58 * width, 0.42 * height],
        [0.88 * width, 0.98 * height],
        [0.12 * width, 0.98 * height],
    ])


def bird_quad(width, height):
    return np.float32([
        [0.22 * width, 0], [0.78 * width, 0],
        [0.78 * width, height - 1], [0.22 * width, height - 1],
    ])


def sample_frame(index=0, scene="straight", size=(640, 360)):
    width, height = size
    road = np.full((height, width, 3), 44, np.uint8)
    ys = np.arange(height, dtype=float)
    drift = 7 * np.sin(index / 13)
    bend = 45 * (1 - ys / height) ** 2 if scene == "curve" else 0
    for side, color in ((-1, (245, 245, 245)), (1, (0, 230, 255))):
        if scene == "occluded" and side == 1 and index >= 10:
            continue
        xs = width * (0.50 + side * 0.21) + bend + drift
        points = np.column_stack((np.broadcast_to(xs, ys.shape), ys)).astype(np.int32)
        cv2.polylines(road, [points], False, color, 9)
    matrix = cv2.getPerspectiveTransform(bird_quad(width, height), source_quad(width, height))
    view = cv2.warpPerspective(road, matrix, size, borderValue=(42, 42, 42))
    view[:int(0.42 * height)] = (120, 91, 67)
    if scene == "shadow":
        view[230:275] = np.rint(view[230:275] * 0.5).astype(np.uint8)
    return view


def open_writer(path, fps, size):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), fps, size)
    if not writer.isOpened():
        raise OSError(f"Cannot open MJPG writer: {path}")
    return writer


def make_video(path, scene="straight", count=30, fps=10.0):
    size = (640, 360)
    writer = open_writer(path, fps, size)
    try:
        for index in range(count):
            writer.write(sample_frame(index, scene, size))
    finally:
        writer.release()


def video_frames(path):
    video = cv2.VideoCapture(str(path))
    if not video.isOpened():
        video.release()
        raise OSError(f"Cannot open video: {path}")
    fps = video.get(cv2.CAP_PROP_FPS)
    previous = None
    index = 0
    try:
        while True:
            ok, image = video.read()
            if not ok:
                break
            observed = video.get(cv2.CAP_PROP_POS_MSEC) / 1000
            if np.isfinite(observed) and observed >= 0 and (
                previous is None or observed > previous
            ):
                stamp, clock = observed, "decoder"
            elif np.isfinite(fps) and fps > 0:
                stamp = index / fps if previous is None else previous + 1 / fps
                clock = "fps_estimate"
            else:
                raise ValueError("Video has neither usable decoder timestamps nor FPS")
            yield index, stamp, clock, image
            previous = stamp
            index += 1
    finally:
        video.release()


def save_image(path, image):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(path), image):
        raise OSError(f"Cannot write image: {path}")
