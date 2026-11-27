import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson2"))
from closed_loop import centerline
from plot_svg import plot
from video_io import save_image


def save_records(output, scenario, rows, example, mode="vision"):
    output.mkdir(parents=True, exist_ok=True)
    with (output / f"{scenario}_{mode}.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    track = [(row["x_m"], row["y_m"]) for row in rows]
    reference = [(x, float(centerline(x, scenario == "straight"))) for x, y in track]
    if len({x for x, _ in track}) > 1:
        plot(output / f"{scenario}_{mode}.svg", {"vehicle": track, "reference": reference},
             "x [m]", "y [m]", equal_scale=True)
    if example is not None:
        save_image(output / f"{scenario}_{mode}.png", example)
