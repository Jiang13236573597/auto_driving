import argparse
from pathlib import Path
import sys

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson2"))
from video_io import sample_frame
from yolo_io import decode, preprocess


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", required=True)
    parser.add_argument("--image", type=Path)
    args = parser.parse_args()

    import onnxruntime as ort
    import torch
    from ultralytics import YOLO

    image = cv2.imread(str(args.image)) if args.image else sample_frame()
    if image is None:
        parser.error("Cannot decode image")
    tensor, geometry = preprocess(image)
    detector = YOLO(args.weights, task="detect")
    network = detector.model.cpu().float().eval()
    with torch.inference_mode():
        native = network(torch.from_numpy(tensor))
        if isinstance(native, (tuple, list)):
            native = native[0]
        native = native.detach().cpu().numpy()

    exported = detector.export(format="onnx", imgsz=640, batch=1, dynamic=False,
                               nms=False, simplify=False, opset=13, device="cpu")
    session = ort.InferenceSession(str(exported), providers=["CPUExecutionProvider"])
    raw = session.run(None, {session.get_inputs()[0].name: tensor})[0]
    if raw.shape != native.shape:
        raise ValueError(f"Output shapes differ: {native.shape} vs {raw.shape}")
    box_delta = np.max(np.abs(native[:, :4] - raw[:, :4]))
    score_delta = np.max(np.abs(native[:, 4:] - raw[:, 4:]))
    print(f"{exported}: shape={raw.shape}, max box delta={box_delta:.6f}px,"
          f" max score delta={score_delta:.8f}")
    before = decode(native, image.shape, geometry)
    after = decode(raw, image.shape, geometry)
    print(f"Postprocessed detections: PyTorch={len(before)}, ONNX={len(after)}")
    assert box_delta < 0.5 and score_delta < 0.005, "Investigate parity before deploying"


if __name__ == "__main__":
    main()
