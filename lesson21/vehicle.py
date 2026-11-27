from dataclasses import dataclass
from math import atan2, cos, isfinite, pi, sin, tan


@dataclass(frozen=True)
class Pose:
    x: float = 0.0
    y: float = 0.0
    yaw: float = 0.0


def wrap(angle):
    return atan2(sin(angle), cos(angle))


def advance(pose, speed, steering, wheelbase, dt):
    if wheelbase <= 0 or dt <= 0 or abs(steering) >= pi / 2:
        raise ValueError("Expected a positive wheelbase, time step and tire angle within ±pi/2")
    if not all(map(isfinite, (pose.x, pose.y, pose.yaw, speed, steering, wheelbase, dt))):
        raise ValueError("Pose and drive inputs must be finite")
    heading_step = (speed / wheelbase) * tan(steering) * dt
    midpoint = pose.yaw + heading_step / 2
    return Pose(pose.x + speed * dt * cos(midpoint),
                pose.y + speed * dt * sin(midpoint), wrap(pose.yaw + heading_step))
