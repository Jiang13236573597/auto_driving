from math import atan, cos, hypot, sin


def clamp(value, low, high):
    return min(high, max(low, value))


def steering_for_point(forward, left, wheelbase=0.32, max_steering=0.5):
    if forward <= 0:
        return None
    distance_squared = forward ** 2 + left ** 2
    if distance_squared < 1e-8:
        return None
    curvature = 2 * left / distance_squared
    return clamp(atan(wheelbase * curvature), -max_steering, max_steering)


def select_target(body_path, lookahead):
    ahead = [(x, y) for x, y in body_path if x > 0.02]
    return next((point for point in ahead if hypot(*point) >= lookahead),
                ahead[-1] if ahead else None)


def to_body(pose, point):
    dx, dy = point[0] - pose.x, point[1] - pose.y
    return (cos(pose.yaw) * dx + sin(pose.yaw) * dy,
            -sin(pose.yaw) * dx + cos(pose.yaw) * dy)
