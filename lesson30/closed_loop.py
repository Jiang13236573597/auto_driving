"""Use the same vision and control logic in deterministic and ROS 2 simulations."""
from collections import deque
from dataclasses import dataclass
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
for location in ("lesson21", "lesson26", "lesson28", "lesson29"):
    sys.path.insert(0, str(root / location))
from behavior import decide
from pursuit import clamp, select_target, steering_for_point, to_body
from sim_camera import HALF_LANE, centerline, image_to_path, render
from vehicle import Pose, advance

DT = 0.05
WHEELBASE = 0.32
FAULT_START = 3.0
FAULT_END = 5.0


@dataclass(frozen=True)
class Command:
    speed: float
    steering: float
    reason: str


def control(now, path, lane_stamp, distance, range_stamp):
    decision = decide(now, lane_stamp, distance, range_stamp)
    if decision.speed_m_s == 0:
        return Command(0.0, 0.0, decision.reason)
    target = select_target(path, 0.67)
    steering = steering_for_point(*target, wheelbase=WHEELBASE) if target else None
    if steering is None:
        return Command(0.0, 0.0, "target_missing")
    return Command(decision.speed_m_s, steering, decision.reason)


def distance_at(pose, scenario):
    return max(0.0, 3.5 - pose.x) if scenario == "obstacle" else 30.0


def run(scenario, use_map=False):
    straight = scenario == "straight"
    pose, speed = Pose(0.2, -0.15, 0), 0.0
    pending = deque()
    path, stamp = [], None
    records = []
    example = None
    for step in range(200):
        now = round(DT * step, 8)
        hidden = scenario == "lost_lane" and FAULT_START <= now < FAULT_END
        dropped = scenario == "drop_frames" and FAULT_START <= now < FAULT_END
        if use_map:
            global_path = [(pose.x + k * 0.06, float(centerline(pose.x + k * 0.06, straight)))
                           for k in range(1, 27)]
            path, stamp = [to_body(pose, point) for point in global_path], now
        elif not dropped:
            image = render(pose, straight, hidden)
            if example is None:
                example = image
            delay = 0.5 if scenario == "delay" else 0.0
            pending.append((now + delay, now, image))
        while pending and pending[0][0] <= now + 1e-10:
            _, frame_stamp, image = pending.popleft()
            path = image_to_path(image)
            stamp = frame_stamp if path else None
        distance = distance_at(pose, scenario)
        command = control(now, path, stamp, distance, now)
        speed += clamp(command.speed - speed, -1.2 * DT, 0.8 * DT)
        pose = advance(pose, speed, command.steering, WHEELBASE, DT)
        error = pose.y - float(centerline(pose.x, straight))
        records.append({"time_s": now, "x_m": pose.x, "y_m": pose.y,
                        "heading_rad": pose.yaw, "speed_m_s": speed, "target_m_s": command.speed,
                        "steering_rad": command.steering, "error_m": error,
                        "obstacle_m": distance, "reason": command.reason})
    return records, example
