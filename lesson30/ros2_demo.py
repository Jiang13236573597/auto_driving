"""Three ROS 2 roles for the lightweight simulation. No physical actuator topic."""
import argparse
from math import atan, tan
from pathlib import Path
import sys

import rclpy
from geometry_msgs.msg import PoseStamped, TwistStamped
from nav_msgs.msg import Path as PathMessage
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image, Range
from std_msgs.msg import String

from closed_loop import DT, FAULT_END, FAULT_START, WHEELBASE, control, distance_at
from pursuit import clamp
from sim_camera import image_to_path, render
from vehicle import Pose, advance

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson17"))
from ros_image import from_image, to_image


def seconds(stamp):
    return stamp.sec + stamp.nanosec / 1e9


class Simulator(Node):
    def __init__(self, scenario):
        super().__init__("course_simulator")
        self.scenario = scenario
        self.pose, self.speed = Pose(0.2, -0.15, 0.0), 0.0
        self.command = None
        self.ticks = 0
        self.images = self.create_publisher(Image, "/course/sim_image", qos_profile_sensor_data)
        self.ranges = self.create_publisher(Range, "/course/sim_range", 5)
        self.create_subscription(TwistStamped, "/course/sim_cmd", self.on_command, 1)
        self.create_timer(DT, self.tick)

    def on_command(self, message):
        self.command = message

    def tick(self):
        now = self.get_clock().now().to_msg()
        if self.command is None or not 0 <= seconds(now) - seconds(self.command.header.stamp) <= 0.2:
            speed_goal, steering = 0.0, 0.0
        else:
            speed_goal = clamp(self.command.twist.linear.x, 0, 0.55)
            steering = (clamp(atan(WHEELBASE * self.command.twist.angular.z / speed_goal), -0.5, 0.5)
                        if speed_goal > 0 else 0.0)
        self.speed += clamp(speed_goal - self.speed, -1.2 * DT, 0.8 * DT)
        self.pose = advance(self.pose, self.speed, steering, WHEELBASE, DT)
        lost = self.scenario == "lost_lane" and FAULT_START <= self.ticks * DT < FAULT_END
        scene = render(self.pose, self.scenario == "straight", lost)
        self.images.publish(to_image(scene, now, "camera_optical"))
        measure = Range()
        measure.header.stamp, measure.header.frame_id = now, "base_link"
        measure.radiation_type = Range.INFRARED
        measure.field_of_view = 0.2
        measure.min_range, measure.max_range = 0.0, 30.0
        measure.range = distance_at(self.pose, self.scenario)
        self.ranges.publish(measure)
        if self.ticks % 20 == 0:
            self.get_logger().info(f"x={self.pose.x:.2f}, y={self.pose.y:.2f}, v={self.speed:.2f}")
        self.ticks += 1


class Perception(Node):
    def __init__(self):
        super().__init__("course_vision")
        self.paths = self.create_publisher(PathMessage, "/course/sim_path", 1)
        self.create_subscription(Image, "/course/sim_image", self.on_image, qos_profile_sensor_data)

    def on_image(self, message):
        path = PathMessage()
        path.header.stamp, path.header.frame_id = message.header.stamp, "base_link"
        for x, y in image_to_path(from_image(message)):
            pose = PoseStamped()
            pose.header = path.header
            pose.pose.position.x, pose.pose.position.y = float(x), float(y)
            pose.pose.orientation.w = 1.0
            path.poses.append(pose)
        self.paths.publish(path)


class Controller(Node):
    def __init__(self):
        super().__init__("course_controller")
        self.path, self.lane_stamp, self.distance, self.range_stamp = [], None, None, None
        self.create_subscription(PathMessage, "/course/sim_path", self.on_path, 1)
        self.create_subscription(Range, "/course/sim_range", self.on_range, 5)
        self.commands = self.create_publisher(TwistStamped, "/course/sim_cmd", 1)
        self.status = self.create_publisher(String, "/course/sim_status", 5)
        self.create_timer(DT, self.tick)

    def on_path(self, message):
        if message.header.frame_id != "base_link":
            self.path, self.lane_stamp = [], None
            return
        self.path = [(pose.pose.position.x, pose.pose.position.y) for pose in message.poses]
        self.lane_stamp = seconds(message.header.stamp) if self.path else None

    def on_range(self, message):
        self.distance, self.range_stamp = message.range, seconds(message.header.stamp)

    def tick(self):
        now = self.get_clock().now().to_msg()
        command = control(seconds(now), self.path, self.lane_stamp, self.distance, self.range_stamp)
        message = TwistStamped()
        message.header.stamp, message.header.frame_id = now, "base_link"
        message.twist.linear.x = command.speed
        message.twist.angular.z = command.speed * tan(command.steering) / WHEELBASE
        self.commands.publish(message)
        self.status.publish(String(data=command.reason))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("role", choices=["sim", "vision", "control"])
    parser.add_argument("--scenario", choices=["straight", "curve", "lost_lane", "obstacle"],
                        default="curve")
    args, ros_args = parser.parse_known_args()
    rclpy.init(args=ros_args)
    node = {"sim": lambda: Simulator(args.scenario), "vision": Perception,
            "control": Controller}[args.role]()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
