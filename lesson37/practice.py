import argparse
import csv
from pathlib import Path
from time import monotonic
import sys

root = Path(__file__).resolve().parents[1]
for name in ("lesson21", "lesson26", "lesson29", "lesson32", "lesson36"):
    sys.path.insert(0, str(root / name))
from capture import open_camera, read_camera
from interlock import Interlock
from pursuit import select_target, steering_for_point
from real_lane import GroundLane
from serial_drive import SerialDrive
from sim_camera import image_to_path, render
from vehicle import Pose


def mock_frames(count):
    epoch = monotonic()
    for index in range(count):
        stamp = epoch + index * 0.05
        image = render(Pose(index * 0.018, 0.10, 0), straight=True,
                       hidden=count // 2 <= index < count // 2 + 4)
        yield index, stamp, image, stamp + 0.01


def live_frames(device, gst, count):
    with open_camera(device, gst) as stream:
        for index in range(count):
            stamp, frame = read_camera(stream)
            yield index, stamp, frame, None
            if frame is None:
                break


def main():
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--device", type=lambda text: int(text) if text.isdecimal() else text)
    source.add_argument("--gst")
    parser.add_argument("--calibration", type=Path)
    parser.add_argument("--width-m", type=float, default=0.84)
    parser.add_argument("--wheelbase-m", type=float, default=0.32)
    parser.add_argument("--speed-m-s", type=float, default=0.12)
    parser.add_argument("--frames", type=int, default=80)
    parser.add_argument("--serial")
    parser.add_argument("--enable-actuation", action="store_true")
    args = parser.parse_args()
    real = args.device is not None or args.gst is not None
    if args.frames < 12 or not 0 < args.speed_m_s <= 0.20 or not args.wheelbase_m > 0:
        parser.error("At least 12 frames, positive wheelbase and speed in (0, 0.20] required")
    if real and not args.calibration:
        parser.error("Provide the measured calibration file for a live camera")
    if bool(args.serial) != args.enable_actuation or args.serial and not real:
        parser.error("Use both --serial and --enable-actuation with the live calibrated camera")
    lane = GroundLane(args.calibration, args.width_m).find if real else image_to_path
    frames = live_frames(args.device, args.gst, args.frames) if real else mock_frames(args.frames)
    interlock = Interlock()
    actuator = None
    output = Path("output")
    output.mkdir(exist_ok=True)
    try:
        with (output / "drive.csv").open("w", newline="") as file:
            log = csv.writer(file)
            log.writerow(["frame", "capture_s", "age_s", "command_m_s", "command_rad", "reason", "mode"])
            for index, stamp, frame, mock_now in frames:
                points = lane(frame) if frame is not None else []
                target = select_target(points, 0.65)
                steering = steering_for_point(*target, wheelbase=args.wheelbase_m, max_steering=0.45) if target else None
                now = monotonic() if mock_now is None else mock_now
                fresh = 0 <= now - stamp <= interlock.max_age
                request = index == 0
                mode = "serial" if args.serial else "shadow" if real else "mock"
                try:
                    if args.serial and request and fresh and steering is not None:
                        actuator = SerialDrive(args.serial)
                        actuator.arm()
                        now = monotonic()
                    reason = interlock.step(now, stamp, steering is not None, True, enable=request)
                    speed, angle = (args.speed_m_s, steering) if reason == "moving" else (0.0, 0.0)
                    if actuator is not None:
                        actuator.send(speed, angle)
                except (OSError, RuntimeError) as error:
                    reason = interlock.step(monotonic(), stamp, bool(points), False)
                    speed, angle = 0.0, 0.0
                    print(f"Controller link failed: {error}", file=sys.stderr)
                log.writerow([index, stamp, round(now-stamp, 6), speed, angle, reason, mode])
                file.flush()
                if args.serial and reason != "moving":
                    break
    finally:
        try:
            if actuator is not None:
                actuator.close()
        finally:
            frames.close()
    print(f"See output/drive.csv ({'live' if real else 'mock'} input).")


if __name__ == "__main__":
    main()
