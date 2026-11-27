"""Color and region masks reused by later lane exercises."""
import cv2
import numpy as np


def color_mask(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    white = cv2.inRange(hsv, (0, 0, 175), (179, 75, 255))
    yellow = cv2.inRange(hsv, (15, 80, 125), (40, 255, 255))
    return cv2.bitwise_or(white, yellow)


def road_region(height, width):
    polygon = np.int32([[
        (width * 0.10, height * 0.99), (width * 0.40, height * 0.43),
        (width * 0.60, height * 0.43), (width * 0.90, height * 0.99),
    ]])
    mask = np.zeros((height, width), np.uint8)
    cv2.fillPoly(mask, polygon, 255)
    return mask


def inspect_masks(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 45, 125)
    colors = color_mask(image)
    region = road_region(*gray.shape)
    return {"colors": colors, "edges": edges, "roi": region,
            "crop_edges": cv2.bitwise_and(edges, region)}
