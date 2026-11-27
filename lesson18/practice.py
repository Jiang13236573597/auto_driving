import argparse
from collections import deque
import json
from pathlib import Path
import sys
from time import sleep


def queue_demo(depth):
    waiting = deque(maxlen=depth)
    ages = []
    for tick in range(20):
        waiting.append(tick)
        if tick % 3 == 0:
            ages.append((tick - waiting.popleft()) * 100)
    return ages


def run_node(args, ros_args):
    import rclpy
    from rclpy.executors import ExternalShutdownException
    from rclpy.node import Node
    from rclpy.qos import QoSProfile, ReliabilityPolicy
    from rclpy.time import Time
    from sensor_msgs.msg import Image
    from std_msgs.msg import String

    root = Path(__file__).resolve().parents[1]
    for location in ("lesson17", "lesson7", "lesson14"):
        sys.path.insert(0, str(root / location))
    from ros_image import from_image
    from lane_pipeline import analyze

    class Perception(Node):
        def __init__(self):
            super().__init__("course_perception")
            self.publisher = self.create_publisher(String, "/course/lane_status", 10)
            self.detections = self.create_publisher(String, "/course/detections", 10)
            qos = QoSProfile(depth=args.depth, reliability=(
                ReliabilityPolicy.BEST_EFFORT if args.best_effort else ReliabilityPolicy.RELIABLE
            ))
            self.create_subscription(Image, "/course/image", self.on_image, qos)
            self.model = None
            if args.weights:
                from ultralytics import YOLO
                self.model = YOLO(args.weights, task="detect")

        def on_image(self, message):
            image = from_image(message)
            stamp = Time.from_msg(message.header.stamp, clock_type=self.get_clock().clock_type)
            age_ms = (self.get_clock().now() - stamp).nanoseconds / 1e6
            if args.work_ms:
                sleep(args.work_ms / 1000)
            _, offset, _ = analyze(image)
            self.publisher.publish(String(data=json.dumps({
                "stamp_ns": stamp.nanoseconds, "frame_id": message.header.frame_id,
                "valid": offset is not None, "offset_bird_px": offset, "arrival_age_ms": age_ms,
            })))
            if self.model is not None:
                result = self.model.predict(image, imgsz=640, device="cpu", verbose=False)[0]
                self.detections.publish(String(data=json.dumps({
                    "stamp_ns": stamp.nanoseconds, "frame_id": message.header.frame_id,
                    "boxes": [{"xyxy": box[:4], "score": box[4], "class_id": int(box[5])}
                              for box in result.boxes.data.cpu().tolist()],
                })))

    rclpy.init(args=ros_args)
    node = Perception()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--depth", type=int, default=3)
    parser.add_argument("--work-ms", type=float, default=0)
    parser.add_argument("--best-effort", action="store_true")
    parser.add_argument("--weights", help="Optional YOLOv8 detection model")
    parser.add_argument("--offline", action="store_true")
    args, ros_args = parser.parse_known_args()
    if args.depth < 1 or args.work_ms < 0:
        parser.error("Depth must be positive and work time nonnegative")
    if args.offline:
        for depth in (1, args.depth, 10):
            print(f"depth={depth}: sample simulated age ms={queue_demo(depth)}")
    else:
        run_node(args, ros_args)


if __name__ == "__main__":
    main()
