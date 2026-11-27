"""Save and check a single decoded image."""
import argparse
from pathlib import Path

import cv2
import numpy as np


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, help="Optional source PNG or JPEG")
    parser.add_argument("--out", type=Path, default=Path("output/first_frame.png"))
    args = parser.parse_args()
    if args.input is None:
        image = np.full((360, 640, 3), 42, np.uint8)
        cv2.line(image, (110, 359), (270, 150), (255, 255, 255), 7)
        cv2.line(image, (530, 359), (370, 150), (0, 220, 255), 7)
    else:
        image = cv2.imread(str(args.input), cv2.IMREAD_COLOR)
        if image is None:
            parser.error(f"Cannot read {args.input}")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(args.out), image):
        raise OSError(f"Cannot write {args.out}")
    print(f"Saved {args.out}: shape={image.shape}, dtype={image.dtype}")


if __name__ == "__main__":
    main()
