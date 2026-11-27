from math import cos, sin, tan
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson21"))
from plot_svg import plot
from vehicle import Pose, advance, wrap


def predict(state, covariance, speed, gyro, dt):
    _, _, heading, bias = state
    jacobian = np.eye(4)
    jacobian[0, 2] = -speed * dt * sin(heading)
    jacobian[1, 2] = speed * dt * cos(heading)
    jacobian[2, 3] = -dt
    delta = np.array([speed * dt * cos(heading), speed * dt * sin(heading),
                      (gyro - bias) * dt, 0.0])
    state = state + delta
    state[2] = wrap(state[2])
    process = np.diag([0.005, 0.005, 0.009, 0.001]) ** 2
    return state, jacobian @ covariance @ jacobian.T + process


def update_position(state, covariance, position):
    measurement = np.eye(4)[:2]
    noise = np.diag([0.07, 0.07]) ** 2
    residual = position - measurement @ state
    innovation = measurement @ covariance @ measurement.T + noise
    gain = np.linalg.solve(innovation, measurement @ covariance).T
    updated = state + gain @ residual
    updated[2] = wrap(updated[2])
    identity_error = np.eye(4) - gain @ measurement
    cov = identity_error @ covariance @ identity_error.T + gain @ noise @ gain.T
    return updated, cov


def main():
    rng = np.random.default_rng(23)
    state = np.zeros(4)
    covariance = np.diag([0.25, 0.25, 0.1, 0.01])
    truth = wheel = Pose()
    dt, wheelbase = 0.05, 0.32
    errors = {"wheel only": [], "fusion": []}
    for step in range(500):
        t = step * dt
        velocity = 0.7 + 0.10 * sin(t)
        steering = 0.20 * sin(t / 2)
        gyro = velocity / wheelbase * tan(steering) + 0.032 + rng.normal(0, 0.014)
        speed = 1.04 * velocity + rng.normal(0, 0.02)
        truth = advance(truth, velocity, steering, wheelbase, dt)
        wheel = advance(wheel, speed, steering + 0.017, wheelbase, dt)
        state, covariance = predict(state, covariance, speed, gyro, dt)
        if step % 10 == 0 and not 8 <= t < 15:
            obs = np.array([truth.x, truth.y]) + rng.normal(0, 0.07, size=2)
            state, covariance = update_position(state, covariance, obs)
        truth_xy = np.array([truth.x, truth.y])
        errors["wheel only"].append((t, float(np.linalg.norm(truth_xy - [wheel.x, wheel.y]))))
        errors["fusion"].append((t, float(np.linalg.norm(truth_xy - state[:2]))))
    for name, points in errors.items():
        values = np.array(points)[:, 1]
        print(f"{name}: RMS error {np.sqrt(np.mean(values ** 2)):.3f} m")
    print(f"Estimated gyro bias {state[3]:.3f} rad/s")
    plot("output/position_error.svg", errors, "time [s]", "position error [m]")


if __name__ == "__main__":
    main()
