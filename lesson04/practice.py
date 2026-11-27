import argparse
from pathlib import Path
import sys

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson2"))
from video_io import sample_frame, save_image
from vision import inspect_masks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", type=Path)
    args = parser.parse_args()
    for scene in (["input"] if args.image else ["straight", "shadow"]):
        image = cv2.imread(str(args.image)) if args.image else sample_frame(scene=scene)
        if image is None:
            parser.error("Cannot read image")
        for name, result in {"source": image, **inspect_masks(image)}.items():
            save_image(Path("output") / f"{scene}_{name}.png", result)


if __name__ == "__main__":
    main()
