import argparse
from pathlib import Path
import sys

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson2"))
from video_io import bird_quad, sample_frame, save_image, source_quad


def example_projection():
    ground = np.float32([[1, 0.7], [1, -0.7], [4, -0.7], [4, 0.7], [2, 0.2]])
    forward, left = ground.T
    focal, cx, cy, height_m = 360, 320, 145, 0.40
    pixels = np.float32(np.column_stack((cx - focal * left / forward,
                                         cy + focal * height_m / forward)))
    matrix = cv2.getPerspectiveTransform(pixels[:4], ground[:4])
    estimate = cv2.perspectiveTransform(pixels[4:].reshape(1, 1, 2), matrix)[0, 0]
    return estimate, float(np.linalg.norm(estimate - ground[4]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--distorted", type=Path, help="Optional image with an NPZ calibration")
    parser.add_argument("--calibration", type=Path, help="NPZ containing camera_matrix/distortion")
    args = parser.parse_args()
    if bool(args.distorted) != bool(args.calibration):
        parser.error("Provide both --distorted and --calibration")
    if args.distorted:
        image = cv2.imread(str(args.distorted))
        if image is None:
            parser.error("Cannot read distorted image")
        with np.load(args.calibration) as calibration:
            corrected = cv2.undistort(image, calibration["camera_matrix"], calibration["distortion"])
        save_image("output/undistorted.png", corrected)

    sample = sample_frame(scene="curve")
    height, width = sample.shape[:2]
    transform = cv2.getPerspectiveTransform(source_quad(width, height), bird_quad(width, height))
    save_image("output/bird.png", cv2.warpPerspective(sample, transform, (width, height)))
    estimate, error = example_projection()
    print(f"Held-out point {estimate}, ground error {error:.6f} m")
    assert error < 1e-4


if __name__ == "__main__":
    main()
