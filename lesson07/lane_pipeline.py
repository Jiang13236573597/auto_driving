from pathlib import Path
import sys

import cv2

root = Path(__file__).resolve().parents[1]
for lesson in ("lesson2", "lesson4"):
    sys.path.insert(0, str(root / lesson))
from video_io import bird_quad, source_quad
from vision import color_mask
from lane_fit import draw_lane, fit_lane


def analyze(image, transform=None):
    height, width = image.shape[:2]
    if transform is None:
        transform = cv2.getPerspectiveTransform(source_quad(width, height), bird_quad(width, height))
    mask = cv2.warpPerspective(color_mask(image), transform, (width, height),
                               flags=cv2.INTER_NEAREST)
    mask[:height // 5] = 0
    fit = fit_lane(mask)
    bird = cv2.warpPerspective(image, transform, (width, height))
    offset = None if fit is None else float(width / 2 - fit[1][:, -1].mean())
    return fit, offset, draw_lane(bird, fit)
