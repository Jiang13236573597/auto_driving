import argparse
from pathlib import Path
import sys

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson2"))
from video_io import sample_frame, save_image
from lane_pipeline import analyze


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", type=Path)
    args = parser.parse_args()
    for name in (["input"] if args.image else ["straight", "curve", "occluded"]):
        image = cv2.imread(str(args.image)) if args.image else sample_frame(15, name)
        if image is None:
            parser.error("Cannot read image")
        _, offset, preview = analyze(image)
        save_image(Path("output") / f"{name}_fit.png", preview)
        print(f"{name}: vehicle-minus-center={offset} bird px")


if __name__ == "__main__":
    main()
