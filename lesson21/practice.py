from math import atan, hypot, sin, tau

from plot_svg import plot
from vehicle import Pose, advance


def trace(steering, count=250, dt=0.04):
    pose = Pose()
    points = [(pose.x, pose.y)]
    for index in range(count):
        pose = advance(pose, 1.0, steering(index * dt), 0.32, dt)
        points.append((pose.x, pose.y))
    return points


def main():
    radius = 1.6
    circle = trace(lambda _: atan(0.32 / radius), 600, tau * radius / 600)
    straight = trace(lambda _: 0.0)
    s_curve = trace(lambda seconds: 0.24 * sin(seconds * 1.1))
    assert abs(straight[-1][0] - 10) < 1e-8 and straight[-1][1] == 0
    assert hypot(*circle[-1]) < 1e-5
    plot("output/trajectories.svg", {"straight": straight, "circle": circle, "S curve": s_curve},
         "x [m]", "y [m]", equal_scale=True)


if __name__ == "__main__":
    main()
