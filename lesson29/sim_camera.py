"""Project a flat, painted test lane from a camera attached to the rear-axle frame."""
from math import cos, sin

import numpy as np

WIDTH = 320
HEIGHT = 200
FOCAL = 151
CY = 62
CX = WIDTH / 2
CAMERA_FORWARD = 0.10
CAMERA_HEIGHT = 0.28
HALF_LANE = 0.42

# Precompute ray/ground intersections in the stationary camera's coordinates.
_R, _C = np.indices((HEIGHT, WIDTH), dtype=np.float32)
_FORWARD = FOCAL * CAMERA_HEIGHT / np.maximum(_R - CY, 1.0)
_LEFT = (CX - _C) * _FORWARD / FOCAL
_RENDERABLE = (_R > CY) & (_FORWARD < 2.8) & (_FORWARD > 0.30)


def centerline(x, straight=False):
    return np.zeros_like(x) if straight else 0.42 * np.sin(x / 1.10)


def render(pose, straight=False, hidden=False):
    forward = _FORWARD + CAMERA_FORWARD
    world_x = pose.x + forward * cos(pose.yaw) - _LEFT * sin(pose.yaw)
    world_y = pose.y + forward * sin(pose.yaw) + _LEFT * cos(pose.yaw)
    signed_y = world_y - centerline(world_x, straight)
    frame = np.full((HEIGHT, WIDTH, 3), 44, dtype=np.uint8)
    frame[:CY + 1] = (118, 90, 68)
    if not hidden:
        frame[_RENDERABLE & (abs(signed_y - HALF_LANE) < 0.020)] = (242, 242, 242)
        frame[_RENDERABLE & (abs(signed_y + HALF_LANE) < 0.020)] = (10, 225, 250)
    return frame


def image_to_path(frame):
    if frame.shape != (HEIGHT, WIDTH, 3):
        raise ValueError("Expected a 320 × 200 simulated bgr8 frame")
    samples = []
    for distance in np.linspace(0.43, 1.50, 21):
        ground_forward = distance - CAMERA_FORWARD
        row = round(CY + FOCAL * CAMERA_HEIGHT / ground_forward)
        row_pixels = frame[row]
        white = np.flatnonzero(np.min(row_pixels, axis=1) > 205)
        yellow = np.flatnonzero((row_pixels[:, 0] < 70) & (row_pixels[:, 1] > 190)
                               & (row_pixels[:, 2] > 190))
        if not len(white) or not len(yellow):
            continue
        camera_forward = FOCAL * CAMERA_HEIGHT / (row - CY)
        left, right = [(CX - float(np.median(side))) * camera_forward / FOCAL
                       for side in (white, yellow)]
        if 0.48 < left - right < 1.20:
            samples.append((camera_forward + CAMERA_FORWARD, (left + right) / 2))
    return samples if len(samples) >= 6 else []
