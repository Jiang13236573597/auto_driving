import argparse
import csv
from math import sqrt
from pathlib import Path
import sys

import numpy as np

root = Path(__file__).resolve().parents[1]
for name in ("lesson21", "lesson24"):
    sys.path.insert(0, str(root / name))
from astar import inflate, search
from plot_svg import plot


def smooth(points, passes=3):
    points = np.asarray(points, dtype=float)
    for _ in range(passes):
        pairs = np.stack((0.75 * points[:-1] + 0.25 * points[1:],
                          0.25 * points[:-1] + 0.75 * points[1:]), axis=1).reshape(-1, 2)
        points = np.vstack((points[0], pairs, points[-1]))
    return points


def round_corners(points, trim_fraction=0.42):
    rounded = [points[0]]
    for previous, corner, following in zip(points, points[1:], points[2:]):
        prior, after = previous - corner, following - corner
        before_length, after_length = np.linalg.norm(prior), np.linalg.norm(after)
        trim = trim_fraction * min(before_length, after_length)
        first = corner + prior * (trim / before_length)
        last = corner + after * (trim / after_length)
        t = np.linspace(0, 1, 65)[:, None]
        rounded.extend((1 - t) ** 2 * first + 2 * (1 - t) * t * corner + t ** 2 * last)
    return np.asarray([*rounded, points[-1]])


def resample(points, spacing=0.05):
    points = np.asarray(points, dtype=float)
    segments = np.linalg.norm(np.diff(points, axis=0), axis=1)
    cumulative = np.r_[0, np.cumsum(segments)]
    if len(points) < 2 or not all(segments > 0) or spacing <= 0:
        raise ValueError("Use distinct points and positive spacing")
    grid = np.linspace(0, cumulative[-1], max(2, round(cumulative[-1] / spacing) + 1))
    return np.column_stack([np.interp(grid, cumulative, points[:, j]) for j in range(2)])


def curvature(a, b, c):
    ab, bc, ac = b - a, c - b, c - a
    scale = np.linalg.norm(ab) * np.linalg.norm(bc) * np.linalg.norm(ac)
    return 0.0 if scale < 1e-10 else 2 * (ab[0] * bc[1] - ab[1] * bc[0]) / scale


def clear(path, blocked, cell_size):
    for start, end in zip(path[:-1], path[1:]):
        distance = float(np.linalg.norm(end - start))
        for point in np.linspace(start, end, max(2, int(distance / (cell_size / 8)) + 2)):
            if tuple(np.floor(point / cell_size + 0.5).astype(int)) in blocked:
                return False
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cell-size", type=float, default=0.60)
    parser.add_argument("--round-corners", action="store_true")
    args = parser.parse_args()
    cell_size = args.cell_size
    if not np.isfinite(cell_size) or cell_size <= 0:
        parser.error("--cell-size must be positive and finite")
    blocked = inflate({(12, row) for row in range(16) if not 5 <= row <= 9}, 27, 16, 1)
    path = search((2, 4), (24, 10), 27, 16, blocked)
    if len(path) < 3:
        raise RuntimeError("Path unavailable")
    # Collapse straight grid runs before smoothing corners.
    grid = np.asarray(path)
    delta = np.diff(grid, axis=0)
    bends = np.flatnonzero(np.any(delta[:-1] != delta[1:], axis=1)) + 1
    waypoints = grid[np.r_[0, bends, len(grid) - 1]] * cell_size
    smooth_path = round_corners(waypoints) if args.round_corners else smooth(waypoints)
    dense = resample(smooth_path)
    kappas = np.array([0, *(curvature(*dense[index-1:index+2]) for index in range(1, len(dense)-1)), 0])
    collision_free = clear(dense, blocked, cell_size)
    max_steering = float(np.max(np.abs(np.arctan(0.32 * kappas))))
    print(f"Clear sampled cells: {collision_free}; max steering: {max_steering:.3f} rad")
    print("Reference accepted:", collision_free and max_steering <= 0.55)
    output = Path("output")
    output.mkdir(exist_ok=True)
    with (output / "path.csv").open("w", newline="") as file:
        rows = csv.writer(file)
        rows.writerow(["x_m", "y_m", "curvature_per_m", "candidate_speed_m_s"])
        for (x, y), kappa in zip(dense, kappas):
            rows.writerow([x, y, kappa, min(0.6, sqrt(0.35 / max(abs(kappa), 0.001)))])
    plot(output / "path.svg", {"grid": waypoints, "smoothed": dense},
         "x [m]", "y [m]", equal_scale=True)


if __name__ == "__main__":
    main()
