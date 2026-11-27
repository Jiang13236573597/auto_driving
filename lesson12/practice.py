import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson11"))
from boxes import iou


def load_records(path):
    records = {}
    for line in path.read_text().splitlines():
        if line.strip():
            record = json.loads(line)
            frame = record["frame"]
            if frame in records:
                raise ValueError(f"Duplicate frame {frame} in {path}")
            records[frame] = record["boxes"]
    return records


def evaluate(truth, predictions, threshold, match_iou=0.5):
    # Only explicitly annotated frames enter scoring, including negative frames.
    counts = {"TP": 0, "FP": 0, "FN": 0}
    cases = []
    for frame, labels in sorted(truth.items()):
        unused = set(range(len(labels)))
        for item in sorted(predictions.get(frame, []), key=lambda box: -box["score"]):
            if item["score"] < threshold:
                continue
            candidates = [(iou(item["xyxy"], labels[index]["xyxy"]), index)
                          for index in sorted(unused)
                          if item["class_id"] == labels[index]["class_id"]]
            overlap, index = max(candidates, default=(0, -1))
            if index >= 0 and overlap >= match_iou:
                unused.remove(index)
                counts["TP"] += 1
            else:
                counts["FP"] += 1
                cases.append({"frame": frame, "kind": "FP", **item})
        counts["FN"] += len(unused)
        cases.extend({"frame": frame, "kind": "FN", **labels[index]} for index in sorted(unused))
    tp, fp, fn = (counts[key] for key in ("TP", "FP", "FN"))
    return {**counts, "precision": tp / (tp + fp) if tp + fp else None,
            "recall": tp / (tp + fn) if tp + fn else None}, cases


def demo():
    label = {"xyxy": [50, 60, 110, 130], "class_id": 2}
    other = {"xyxy": [160, 55, 190, 100], "class_id": 2}
    return ({0: [label], 1: [label], 2: []},
            {0: [{**label, "score": 0.91}],
             1: [{**label, "score": 0.48}],
             2: [{**other, "score": 0.52}]})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--truth", type=Path)
    parser.add_argument("--predictions", type=Path)
    args = parser.parse_args()
    if bool(args.truth) != bool(args.predictions):
        parser.error("Provide both annotation and prediction JSONL")
    truth, predictions = (load_records(args.truth), load_records(args.predictions)) if args.truth else demo()
    if not truth:
        parser.error("Annotations are empty")
    output = Path("output")
    output.mkdir(exist_ok=True)
    for threshold in (0.25, 0.60):
        metrics, cases = evaluate(truth, predictions, threshold)
        print(threshold, metrics)
        (output / f"errors_{threshold:.2f}.json").write_text(json.dumps(cases, indent=2))


if __name__ == "__main__":
    main()
