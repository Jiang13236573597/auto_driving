import csv
from pathlib import Path

from interlock import Interlock


def replay():
    interlock = Interlock()
    cases = [
        (0.00, 0.00, True, True, False, False, "waiting_enable"),
        (0.10, 0.09, True, True, False, True, "moving"),
        (0.20, 0.19, False, True, False, False, "lane_missing"),
        (0.30, 0.29, True, True, False, False, "waiting_enable"),
        (0.40, 0.39, True, True, False, True, "moving"),
        (0.71, 0.40, True, True, False, False, "capture_stale"),
        (0.80, 0.79, True, True, False, True, "moving"),
        (0.90, 0.89, True, False, False, False, "link_lost"),
        (1.00, 0.99, True, True, True, True, "emergency"),
        (1.10, 1.09, True, True, False, False, "waiting_enable"),
    ]
    log = []
    for stamp, capture, found, link, estop, enable, expected in cases:
        reason = interlock.step(stamp, capture, found, link, estop, enable)
        assert reason == expected, (reason, expected)
        log.append([stamp, capture, found, link, estop, enable, reason])
    return log


def main():
    path = Path("output/interlock.csv")
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="") as file:
        csv.writer(file).writerows([
            ["now_s", "frame_s", "lane_found", "link_ok", "estop", "enable", "result"], *replay()
        ])
    print(f"Verified {path}")


if __name__ == "__main__":
    main()
