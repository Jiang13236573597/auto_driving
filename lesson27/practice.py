from collections import deque
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson21"))
from plot_svg import plot


class SpeedPID:
    def __init__(self, kp=1.4, ki=1.6, kd=0.04, limit=1.0):
        self.kp, self.ki, self.kd, self.limit = kp, ki, kd, limit
        self.integral = 0.0
        self.previous_speed = None

    def step(self, target, speed, dt):
        if dt <= 0:
            raise ValueError("dt must be positive")
        if target <= 0:
            self.integral, self.previous_speed = 0.0, speed
            return 0.0
        error = target - speed
        measured_derivative = (0 if self.previous_speed is None else
                               (speed - self.previous_speed) / dt)
        self.previous_speed = speed
        p_and_d = self.kp * error - self.kd * measured_derivative
        trial = self.integral + error * dt
        unconstrained = p_and_d + self.ki * trial
        if (0 <= unconstrained <= self.limit or
                (unconstrained > self.limit and error < 0) or
                (unconstrained < 0 and error > 0)):
            self.integral = trial
        return max(0.0, min(self.limit, p_and_d + self.ki * self.integral))


def main():
    control = SpeedPID()
    dt, response, speed = 0.02, 0.24, 0.0
    queued = deque([0.0] * 5)
    traces = {"target": [], "speed": [], "throttle": []}
    for index in range(450):
        t = dt * index
        target = 0.72 if t < 3.5 else 0.35 if t < 6.0 else 0.0
        throttle = control.step(target, speed, dt)
        queued.append(throttle)
        speed += dt * (queued.popleft() - speed) / response
        for key, value in (("target", target), ("speed", speed), ("throttle", throttle)):
            traces[key].append((t, value))
    assert abs(traces["speed"][170][1] - 0.72) < 0.05
    assert speed < 0.01
    plot("output/speed.svg", traces, "time [s]", "speed [m/s] or throttle [0–1]")


if __name__ == "__main__":
    main()
