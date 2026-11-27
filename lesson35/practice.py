import argparse
import csv
from pathlib import Path

import numpy as np


def fixture():
    random = np.random.default_rng(35)
    commands = np.repeat([0.0, 0.08, 0.12, 0.16, 0.20, 0.24, 0.28, 0.32], 8)
    speeds = np.maximum(0, 0.92 * (commands - 0.11) + random.normal(0, 0.007, len(commands)))
    return commands, speeds


def load(path):
    with path.open(newline="") as file:
        rows = list(csv.DictReader(file))
    return tuple(np.asarray([float(row[key]) for row in rows])
                 for key in ("command", "measured_m_s"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    commands, speeds = load(args.csv) if args.csv else fixture()
    if len(commands) < 4 or not np.isfinite([commands, speeds]).all():
        parser.error("Use at least four finite command/speed measurements")
    moving = speeds > 0.025
    if len(np.unique(commands[moving])) < 2:
        parser.error("At least two moving command levels are needed")
    gain, intercept = np.polyfit(commands[moving], speeds[moving], 1)
    if gain <= 0:
        raise ValueError("Estimated gain must be positive")
    dead_zone = -intercept / gain
    estimate = np.maximum(0, gain * (commands - dead_zone))
    result = float(np.sqrt(np.mean((speeds - estimate) ** 2)))
    print(f"gain={gain:.3f} m/s per command unit, dead zone≈{dead_zone:.3f}, RMSE={result:.3f} m/s")
    if args.csv is None:
        assert 0.08 < dead_zone < 0.15 and result < 0.02


if __name__ == "__main__":
    main()
