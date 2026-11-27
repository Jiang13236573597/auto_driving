import argparse
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("role", choices=["publisher", "subscriber"])
    args, ros_args = parser.parse_known_args()

    import rclpy
    from rclpy.executors import ExternalShutdownException
    from rclpy.node import Node
    from sensor_msgs.msg import Image
    from ros_image import from_image, to_image

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson2"))
    from video_io import sample_frame, save_image

    class ImageExercise(Node):
        def __init__(self):
            super().__init__(f"course_image_{args.role}")
            self.index = 0
            if args.role == "publisher":
                self.publisher = self.create_publisher(Image, "/course/image", 5)
                self.create_timer(0.1, self.publish_frame)
            else:
                self.create_subscription(Image, "/course/image", self.receive_frame, 5)

        def publish_frame(self):
            image = sample_frame(self.index, "curve")
            message = to_image(image, self.get_clock().now().to_msg(), "camera_optical")
            self.publisher.publish(message)
            self.index += 1

        def receive_frame(self, message):
            if self.index == 0:
                image = from_image(message)
                save_image("output/received.png", image)
                self.get_logger().info(f"Saved first frame {image.shape} from {message.header.frame_id}")
            self.index += 1

    rclpy.init(args=ros_args)
    node = ImageExercise()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
