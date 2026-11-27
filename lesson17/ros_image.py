"""Convert the course's packed bgr8/mono8 messages without cv_bridge."""
import numpy as np

from sensor_msgs.msg import Image


def to_image(image, stamp, frame_id):
    message = Image()
    message.header.stamp, message.header.frame_id = stamp, frame_id
    message.height, message.width = image.shape[:2]
    channels = 1 if image.ndim == 2 else 3
    message.encoding = "mono8" if channels == 1 else "bgr8"
    message.step = message.width * channels
    message.is_bigendian = 0
    message.data = np.ascontiguousarray(image, dtype=np.uint8).tobytes()
    return message


def from_image(message):
    channels = {"mono8": 1, "bgr8": 3}.get(message.encoding)
    if channels is None or message.step != message.width * channels:
        raise ValueError(f"Expected packed mono8/bgr8, got {message.encoding} step={message.step}")
    array = np.frombuffer(message.data, dtype=np.uint8)
    if len(array) != message.height * message.step:
        raise ValueError("Image payload length does not match its dimensions")
    return array.reshape(message.height, message.width, channels)
