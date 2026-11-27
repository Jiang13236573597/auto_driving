import argparse
from pathlib import Path
import sys

import cv2
import numpy as np

root = Path(__file__).resolve().parents[1]
for lesson in ("lesson2", "lesson4"):
    sys.path.insert(0, str(root / lesson))
from video_io import open_writer, sample_frame, save_image, video_frames
from vision import inspect_masks


def detect_lines(image):
    edges = inspect_masks(image)["crop_edges"]
    segments = cv2.HoughLinesP(edges, 1, np.pi / 180, 28,
                               minLineLength=30, maxLineGap=18)
    height, width = edges.shape
    sides = {"left": [], "right": []}
    for x1, y1, x2, y2 in ([] if segments is None else segments.reshape(-1, 4)):
        if abs(y2 - y1) < 15:
            continue
        dx_dy = (x2 - x1) / (y2 - y1)
        midpoint = (x1 + x2) / 2
        if dx_dy < -0.15 and midpoint < width / 2:
            sides["left"].extend(((y1, x1), (y2, x2)))
        if dx_dy > 0.15 and midpoint > width / 2:
            sides["right"].extend(((y1, x1), (y2, x2)))
    result = image.copy()
    for side, points in sides.items():
        if not points:
            continue
        y, x = np.asarray(points).T
        slope, intercept = np.polyfit(y, x, 1)
        top, bottom = round(height * 0.52), height - 1
        ends = [(round(slope * row + intercept), row) for row in (top, bottom)]
        cv2.line(result, ends[0], ends[1], (40, 230, 30), 4)
    return result, {side: bool(points) for side, points in sides.items()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", type=Path)
    args = parser.parse_args()
    if not args.video:
        for name in ("straight", "occluded"):
            result, status = detect_lines(sample_frame(15, name))
            save_image(Path("output") / f"{name}.png", result)
            print(name, status)
        return
    writer = None
    try:
        for index, stamp, _, image in video_frames(args.video):
            result, status = detect_lines(image)
            if writer is None:
                writer = open_writer("output/lane.avi", 10, (image.shape[1], image.shape[0]))
            writer.write(result)
            print(index, f"{stamp:.3f}", status)
    finally:
        if writer is not None:
            writer.release()


if __name__ == "__main__":
    main()
