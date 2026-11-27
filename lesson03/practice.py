import argparse
from pathlib import Path
import sys

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson2"))
from video_io import sample_frame, save_image


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", type=Path)
    args = parser.parse_args()
    image = sample_frame() if args.image is None else cv2.imread(str(args.image))
    if image is None:
        parser.error("Cannot read image")
    height, width = image.shape[:2]
    x0, y0 = width // 8, height // 2
    region = image[y0:, x0:width - x0]
    small = cv2.resize(region, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    small_h, small_w = small.shape[:2]
    u, v = small_w // 2, small_h // 2
    x = x0 + (u + 0.5) * region.shape[1] / small_w - 0.5
    y = y0 + (v + 0.5) * region.shape[0] / small_h - 0.5
    marked = image.copy()
    cv2.circle(marked, (round(x), round(y)), 7, (0, 0, 255), -1)
    cv2.circle(small, (u, v), 4, (0, 0, 255), -1)
    for name, result in {"mapping": marked, "small": small, "gray": gray}.items():
        save_image(Path("output") / f"{name}.png", result)
    print(f"ROI aliases source: {np.shares_memory(region, image)}; point=({x:.2f}, {y:.2f})")


if __name__ == "__main__":
    main()
