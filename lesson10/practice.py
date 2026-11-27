import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson2"))
from video_io import sample_frame, save_image, video_frames

import cv2


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", required=True, help="YOLOv8 detection weights, e.g. yolov8n.pt")
    parser.add_argument("--video", type=Path)
    parser.add_argument("--limit", type=int, default=30)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--confidence", type=float, default=0.25)
    args = parser.parse_args()
    if args.limit <= 0:
        parser.error("--limit must be positive")
    if not 0 <= args.confidence <= 1:
        parser.error("--confidence must be within [0,1]")

    from ultralytics import YOLO
    from itertools import islice

    model = YOLO(args.weights, task="detect")
    frames = (video_frames(args.video) if args.video else
              ((index, index / 10, "synthetic", sample_frame(index)) for index in range(4)))
    out = Path("output")
    out.mkdir(exist_ok=True)
    with (out / "detections.jsonl").open("w") as file:
        for index, stamp, _, image in islice(frames, args.limit):
            result = model.predict(image, imgsz=640, conf=args.confidence,
                                   device=args.device, verbose=False)[0]
            detections = []
            for box, score, category in zip(result.boxes.xyxy.cpu().tolist(),
                                            result.boxes.conf.cpu().tolist(),
                                            result.boxes.cls.cpu().tolist()):
                cls = int(category)
                name = result.names[cls]
                detections.append({"xyxy": box, "score": score, "class_id": cls, "name": name})
                x1, y1, x2, y2 = map(round, box)
                cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(image, f"{name} {score:.2f}", (x1, max(12, y1 - 4)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
            file.write(json.dumps({"frame": index, "time_s": stamp, "boxes": detections}) + "\n")
            if index % 5 == 0:
                save_image(out / f"frame_{index:03d}.png", image)


if __name__ == "__main__":
    main()
