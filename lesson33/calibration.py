import csv
from pathlib import Path

import cv2
import numpy as np


def load_points(path):
    with Path(path).open(newline="") as file:
        rows = list(csv.DictReader(file))
    if not rows:
        raise ValueError(f"No calibration points in {path}")
    pixels = np.float64([(float(row["u_px"]), float(row["v_px"])) for row in rows])
    ground = np.float64([(float(row["forward_m"]), float(row["left_m"])) for row in rows])
    if not np.isfinite(pixels).all() or not np.isfinite(ground).all():
        raise ValueError("Calibration coordinates must be finite")
    return pixels, ground


def project(homography, pixels):
    mapped = cv2.perspectiveTransform(np.asarray(pixels, np.float64).reshape(1, -1, 2), homography)
    return mapped[0]


def fit_ground(rectified_pixels, ground):
    if len(ground) < 4:
        raise ValueError("Use at least four non-collinear correspondences")
    matrix, _ = cv2.findHomography(rectified_pixels, ground, method=0)
    if matrix is None or abs(np.linalg.det(matrix)) < 1e-12:
        raise ValueError("Degenerate ground correspondences")
    return matrix


def solve_intrinsics(paths, corners, square_m):
    if square_m <= 0 or min(corners) < 3:
        raise ValueError("Invalid chessboard geometry")
    object_grid = np.zeros((corners[0] * corners[1], 3), dtype=np.float32)
    object_grid[:, :2] = np.mgrid[0:corners[0], 0:corners[1]].T.reshape(-1, 2) * square_m
    observations, image_size, used = [], None, []
    for path in paths:
        image = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        if image is None:
            raise OSError(f"Cannot read {path}")
        size = (image.shape[1], image.shape[0])
        if image_size is not None and image_size != size:
            raise ValueError("All calibration images must have the same resolution")
        image_size = size
        found, points = cv2.findChessboardCorners(image, corners)
        if not found:
            continue
        cv2.cornerSubPix(image, points, (7, 7), (-1, -1),
                         (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_MAX_ITER, 35, 0.001))
        observations.append(points)
        used.append(path)
    if len(observations) < 8:
        raise ValueError(f"Use more diverse views; only {len(observations)} successful detections")
    objects = [object_grid] * len(observations)
    error, camera, distortion, rvecs, tvecs = cv2.calibrateCamera(objects, observations, image_size,
                                                                  None, None)
    per_image = []
    for path, expected, rotation, translation in zip(used, observations, rvecs, tvecs):
        projected, _ = cv2.projectPoints(object_grid, rotation, translation, camera, distortion)
        per_image.append((path, float(np.sqrt(np.mean(np.sum((projected-expected)[:, 0] ** 2, axis=1))))))
    return camera, distortion, image_size, error, per_image


def rectify_points(pixels, camera, distortion):
    return cv2.undistortPoints(pixels.reshape(-1, 1, 2), camera, distortion, P=camera)[:, 0]
