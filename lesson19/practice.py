import argparse


def optical_to_base(point, translation=(0.15, 0.0, 0.32)):
    x_right, y_down, z_forward = point
    return (z_forward + translation[0], -x_right + translation[1], -y_down + translation[2])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--broadcast", action="store_true")
    args, ros_args = parser.parse_known_args()
    point = (0.2, 0.1, 2.0)
    expected = (2.15, -0.2, 0.22)
    assert all(abs(a - b) < 1e-9 for a, b in zip(optical_to_base(point), expected))
    print("optical", point, "=> base", optical_to_base(point))
    if not args.broadcast:
        return

    import rclpy
    from geometry_msgs.msg import TransformStamped
    from rclpy.executors import ExternalShutdownException
    from rclpy.node import Node
    from tf2_ros.static_transform_broadcaster import StaticTransformBroadcaster

    rclpy.init(args=ros_args)
    node = Node("course_camera_transform")
    broadcaster = StaticTransformBroadcaster(node)
    transform = TransformStamped()
    transform.header.stamp = node.get_clock().now().to_msg()
    transform.header.frame_id = "base_link"
    transform.child_frame_id = "camera_optical"
    transform.transform.translation.x = 0.15
    transform.transform.translation.z = 0.32
    # Rotation sends optical (x, y, z) to base (z, -x, -y).
    transform.transform.rotation.x = -0.5
    transform.transform.rotation.y = 0.5
    transform.transform.rotation.z = -0.5
    transform.transform.rotation.w = 0.5
    broadcaster.sendTransform(transform)
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
