"""White left tape and yellow right tape on a measured, flat practice course."""
import cv2
import numpy as np


class GroundLane:
    def __init__(self, calibration_file, expected_width):
        if expected_width <= 0.1:
            raise ValueError("Enter measured tape center-to-center width in meters")
        with np.load(calibration_file) as calibration:
            self.camera = calibration["camera_matrix"]
            self.distortion = calibration["distortion"]
            self.size = tuple(calibration["size"])
            ground_to_pixel = np.linalg.inv(calibration["pixel_to_ground"])
        self.width = expected_width
        self.forward = np.linspace(0.30, 1.25, 22)
        self.left = np.linspace(-0.90, 0.90, 181)
        f, l = np.meshgrid(self.forward, self.left, indexing="ij")
        uv = cv2.perspectiveTransform(np.stack((f, l), axis=-1).reshape(1, -1, 2), ground_to_pixel)
        u, v = uv[0].reshape(len(self.forward), len(self.left), 2).transpose(2, 0, 1)
        self.u, self.v = u.astype(np.float32), v.astype(np.float32)

    def find(self, frame):
        if (frame.shape[1], frame.shape[0]) != self.size:
            raise ValueError(f"Image resolution must match calibration: {self.size}")
        rectified = cv2.undistort(frame, self.camera, self.distortion)
        sample = cv2.remap(rectified, self.u, self.v, cv2.INTER_NEAREST)
        hsv = cv2.cvtColor(sample, cv2.COLOR_BGR2HSV)
        white = cv2.inRange(hsv, (0, 0, 175), (179, 75, 255)) > 0
        yellow = cv2.inRange(hsv, (15, 80, 125), (40, 255, 255)) > 0
        points = []
        for x, left_mask, right_mask in zip(self.forward, white, yellow):
            if left_mask.any() and right_mask.any():
                left = float(np.median(self.left[left_mask]))
                right = float(np.median(self.left[right_mask]))
                if 0.65 * self.width < left - right < 1.35 * self.width:
                    points.append((float(x), (left + right) / 2))
        return points if len(points) >= 6 else []
