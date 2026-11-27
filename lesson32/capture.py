from contextlib import contextmanager
import sys
from time import monotonic

import cv2


@contextmanager
def open_camera(device=None, gst=None):
    if gst is not None:
        stream = cv2.VideoCapture(gst, cv2.CAP_GSTREAMER)
    else:
        api = cv2.CAP_V4L2 if sys.platform.startswith("linux") else cv2.CAP_ANY
        stream = cv2.VideoCapture(device, api)
        stream.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Backend-dependent hint.
    try:
        if not stream.isOpened():
            raise OSError("Cannot open camera. Check device access, backend and camera format.")
        yield stream
    finally:
        stream.release()


def read_camera(stream):
    ok, image = stream.read()
    return monotonic(), image if ok and image is not None and image.size else None
