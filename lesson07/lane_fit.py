"""Fit x as a quadratic function of image row in a bird's-eye mask."""
import cv2
import numpy as np


def fit_lane(mask, expected_width=None):
    height, width = mask.shape
    nonzero_y, nonzero_x = np.nonzero(mask)
    histogram = np.count_nonzero(mask[height // 2:], axis=0)
    half = width // 2
    if max(histogram[:half], default=0) < 4 or max(histogram[half:], default=0) < 4:
        return None
    seeds = [int(np.argmax(histogram[:half])), int(np.argmax(histogram[half:])) + half]
    margin = max(8, width // 12)
    grid = np.linspace(height * 0.25, height - 3, 25)
    boundaries = []
    for seed in seeds:
        center = seed
        pixels = []
        for bottom in range(height, 0, -max(1, height // 10)):
            top = max(0, bottom - max(1, height // 10))
            indices = np.flatnonzero(
                (nonzero_y >= top) & (nonzero_y < bottom) & (abs(nonzero_x - center) < margin)
            )
            if len(indices) >= 8:
                center = float(np.median(nonzero_x[indices]))
                pixels.append(indices)
        if len(pixels) < 5:
            return None
        selected = np.concatenate(pixels)
        fit = np.polyfit(nonzero_y[selected] / height, nonzero_x[selected], 2)
        x_values = np.polyval(fit, grid / height)
        boundaries.append(x_values)
    widths = boundaries[1] - boundaries[0]
    nominal = expected_width or width * 0.42
    if np.any((widths < 0.5 * nominal) | (widths > 1.5 * nominal)):
        return None
    return grid, np.asarray(boundaries)


def draw_lane(image, fit):
    result = image.copy()
    if fit is None:
        return result
    rows, boundaries = fit
    for values, color in [(boundaries[0], (255, 0, 0)), (boundaries[1], (0, 0, 255)),
                          (boundaries.mean(axis=0), (0, 255, 0))]:
        points = np.rint(np.column_stack((values, rows))).astype(np.int32)
        cv2.polylines(result, [points], False, color, 2)
    return result
