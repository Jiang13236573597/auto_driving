from math import hypot, pi, sin
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson21"))
from plot_svg import plot
from vehicle import Pose, advance


def encoder_speed(ticks, ticks_per_rev, radius, dt):
    return ticks / ticks_per_rev * 2 * pi * radius / dt


def main():
    rng = Random(22)
    dt, radius, ticks_per_rev = 0.05, 0.044, 2048
    truth = measured = Pose()
    true_points, odom_points = [], []
    ticks_exact = 0.0
    last_ticks = 0
    for index in range(500):
        time_s = index * dt
        steering = 0.28 * sin(0.6 * time_s)
        speed = 0.75
        truth = advance(truth, speed, steering, 0.32, dt)
        ticks_exact += (1.04 * speed + rng.gauss(0, 0.02)) * dt * ticks_per_rev / (2 * pi * radius)
        ticks_total = round(ticks_exact)
        speed_read = encoder_speed(ticks_total - last_ticks, ticks_per_rev, radius, dt)
        last_ticks = ticks_total
        measured = advance(measured, speed_read, steering + 0.010, 0.32, dt)
        true_points.append((truth.x, truth.y))
        odom_points.append((measured.x, measured.y))
    print(f"Final position error: {hypot(measured.x-truth.x, measured.y-truth.y):.3f} m")
    plot("output/odometry.svg", {"truth": true_points, "odometry": odom_points},
         "x [m]", "y [m]", equal_scale=True)


if __name__ == "__main__":
    main()
