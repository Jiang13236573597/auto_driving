import csv
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
for lesson in ("lesson2", "lesson7"):
    sys.path.insert(0, str(root / lesson))
from video_io import sample_frame
from lane_pipeline import analyze
from lane_filter import LaneFilter


def main():
    output = Path("output")
    output.mkdir(exist_ok=True)
    with (output / "lane_replay.csv").open("w", newline="") as file:
        rows = csv.writer(file)
        rows.writerow(["scene", "capture_s", "observation_px", "filtered_px",
                       "evidence_s", "status"])
        for scene in ("straight", "curve", "occluded"):
            lane_filter = LaneFilter()
            for index in range(22):
                _, offset, _ = analyze(sample_frame(index, scene))
                stamp = index / 10
                result = lane_filter.update(stamp, offset)
                rows.writerow([scene, stamp, offset, result.value, result.stamp, result.status])
    check = LaneFilter()
    assert check.update(0.0, 0.0).status == "fresh"
    assert check.update(0.1, 100.0).status == "held"
    assert check.update(0.3, None).status == "missing"
    assert check.update(0.4, 6.0).status == "fresh"
    print("Fresh/held/missing transitions verified; see output/lane_replay.csv")


if __name__ == "__main__":
    main()
