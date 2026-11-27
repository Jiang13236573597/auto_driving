import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson11"))
from boxes import iou


class Tracker:
    def __init__(self, max_gap=2, min_iou=0.20):
        self.max_gap = max_gap
        self.min_iou = min_iou
        self.next_id = 1
        self.last = -1
        self.active = {}

    def update(self, frame, boxes):
        if frame <= self.last:
            raise ValueError("Frame indices must increase")
        self.last = frame
        self.active = {key: item for key, item in self.active.items()
                       if frame - item[0] <= self.max_gap + 1}
        matches = []
        for key, (_, old) in self.active.items():
            for index, box in enumerate(boxes):
                if old["class_id"] == box["class_id"]:
                    overlap = iou(old["xyxy"], box["xyxy"])
                    if overlap >= self.min_iou:
                        matches.append((-overlap, key, index))
        lookup, used = {}, set()
        for _, key, index in sorted(matches):
            if key not in used and index not in lookup:
                lookup[index] = key
                used.add(key)
        output = []
        for index, box in enumerate(boxes):
            key = lookup.get(index)
            if key is None:
                key = self.next_id
                self.next_id += 1
            self.active[key] = (frame, box)
            output.append({**box, "track_id": key})
        return output


def generated():
    for frame in range(15):
        boxes = []
        for x, hidden in ((20 + frame * 7, frame in (7, 8)), (132 - frame * 7, False)):
            if not hidden:
                boxes.append({"xyxy": [x, 40, x + 32, 70], "class_id": 2, "score": 0.9})
        yield {"frame": frame, "boxes": boxes}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--detections", type=Path)
    parser.add_argument("--max-gap", type=int, default=2)
    args = parser.parse_args()
    if args.max_gap < 0:
        parser.error("--max-gap must be nonnegative")
    records = (map(json.loads, args.detections.read_text().splitlines()) if args.detections
               else generated())
    tracker = Tracker(max_gap=args.max_gap)
    output = Path("output")
    output.mkdir(exist_ok=True)
    traces = {}
    with (output / "tracks.jsonl").open("w") as file:
        for record in records:
            tracks = tracker.update(record["frame"], record["boxes"])
            file.write(json.dumps({**record, "boxes": tracks}) + "\n")
            for item in tracks:
                x1, y1, x2, y2 = item["xyxy"]
                traces.setdefault(item["track_id"], []).append((record["frame"], (x1 + x2) / 2))
    traces_svg = []
    max_frame = max((frame for seq in traces.values() for frame, _ in seq), default=1)
    max_x = max((x for seq in traces.values() for _, x in seq), default=1)
    for key, points in sorted(traces.items()):
        color = ("#0077b6", "#e76f51", "#2a9d8f", "#8a5aab")[key % 4]
        pairs = " ".join(f"{32 + 365 * f / max(1, max_frame):.1f},"
                         f"{170 - 140 * x / max(1, max_x):.1f}" for f, x in points)
        traces_svg.append(f'<polyline points="{pairs}" stroke="{color}" stroke-width="2" fill="none"/>')
    (output / "tracks.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="430" height="200">'
        '<rect width="100%" height="100%" fill="white"/>'
        '<path d="M32 20V170H403" stroke="black" fill="none"/>'
        '<text x="355" y="190">frame</text><text x="3" y="16">center x</text>'
        + "".join(traces_svg) + '</svg>\n'
    )
    print("Track IDs:", sorted(traces))


if __name__ == "__main__":
    main()
