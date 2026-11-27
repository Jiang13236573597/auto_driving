import argparse
from dataclasses import asdict
import json
from pathlib import Path
import shutil
from time import perf_counter
import sys

import cv2
import numpy as np

root = Path(__file__).resolve().parents[1]
for name in ("lesson2", "lesson7", "lesson14", "lesson15"):
    sys.path.insert(0, str(root / name))
from video_io import open_writer, sample_frame, save_image, video_frames
from lane_pipeline import analyze
from yolo_io import decode, preprocess
from engine import Engine


def backend(args):
    if args.engine:
        return Engine(args.engine).run, "TensorRT"
    if args.onnx:
        import onnxruntime as ort
        session = ort.InferenceSession(str(args.onnx), providers=["CPUExecutionProvider"])
        name = session.get_inputs()[0].name
        return lambda tensor: session.run(None, {name: tensor})[0], "ONNX CPU"
    return None, "lane-only"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", type=Path)
    models = parser.add_mutually_exclusive_group()
    models.add_argument("--engine", type=Path)
    models.add_argument("--onnx", type=Path)
    models.add_argument("--compare", nargs=2, type=Path, metavar=("FP32", "FP16"))
    parser.add_argument("--limit", type=int, default=30)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    if args.compare:
        engines = [Engine(path) for path in args.compare]
        source = next(video_frames(args.video))[3] if args.video else sample_frame()
        tensor, geometry = preprocess(source)
        first, second = [engine.run(tensor) for engine in engines]
        if first.shape != second.shape:
            raise ValueError("Engine output shapes differ")
        print("Raw max |delta|:", float(np.max(np.abs(first - second))))
        for label, raw in zip(("FP32", "FP16"), (first, second)):
            print(label, [asdict(item) for item in decode(raw, source.shape, geometry)])
        return
    infer, mode = backend(args)
    if infer is not None:
        probe, _ = preprocess(sample_frame())
        for _ in range(3):
            infer(probe)
    source = iter(video_frames(args.video) if args.video else
                  ((i, i / 10, "generated", sample_frame(i, "curve")) for i in range(args.limit)))
    out = Path("output")
    out.mkdir(exist_ok=True)
    rows, writer = [], None
    stats = shutil.which("tegrastats")
    stages = ("decode_ms", "lane_ms", "prep_ms", "infer_ms", "post_ms", "total_ms")
    try:
        with (out / "frames.jsonl").open("w") as file:
            for _ in range(args.limit):
                t0 = perf_counter()
                frame = next(source, None)
                if frame is None:
                    break
                index, stamp, _, image = frame
                t1 = perf_counter()
                _, offset, bird = analyze(image)
                t2 = perf_counter()
                if infer is None:
                    t3 = t4 = t5 = t2
                    detections = []
                else:
                    tensor, geometry = preprocess(image)
                    t3 = perf_counter()
                    raw = infer(tensor)
                    t4 = perf_counter()
                    detections = decode(raw, image.shape, geometry)
                    t5 = perf_counter()
                times = [(t1-t0), (t2-t1), (t3-t2), (t4-t3), (t5-t4), (t5-t0)]
                rows.append(np.asarray(times) * 1000)
                file.write(json.dumps({"frame": index, "time_s": stamp, "mode": mode,
                                       "lane_px": offset, "boxes": [asdict(d) for d in detections],
                                       **dict(zip(stages, rows[-1]))}) + "\n")
                for box in detections:
                    x0, y0, x1, y1 = map(round, box.xyxy)
                    cv2.rectangle(image, (x0, y0), (x1, y1), (0, 255, 0), 2)
                preview = np.hstack((image, bird))
                if writer is None:
                    save_image(out / "first_frame.png", preview)
                    writer = open_writer(out / "preview.avi", 10,
                                         (preview.shape[1], preview.shape[0]))
                writer.write(preview)
    finally:
        if writer is not None:
            writer.release()
        if hasattr(source, "close"):
            source.close()
    if not rows:
        raise ValueError("No input frames decoded")
    summary = {"backend": mode, "frames": len(rows), "source": "video" if args.video else "generated",
               "tegrastats": stats, "p50_ms": dict(zip(stages, np.percentile(rows, 50, axis=0))),
               "p95_ms": dict(zip(stages, np.percentile(rows, 95, axis=0)))}
    text = json.dumps(summary, indent=2)
    (out / "benchmark.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
