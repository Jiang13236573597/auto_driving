import argparse
import csv
from pathlib import Path
from time import monotonic, sleep
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson2"))
from video_io import sample_frame, save_image, video_frames
from capture import open_camera, read_camera


def live_frames(device, gst, count):
    with open_camera(device, gst) as camera:
        for index in range(count):
            stamp, frame = read_camera(camera)
            yield index, stamp, "host_return", frame
            if frame is None:
                return


def simulated(count, drop):
    for index in range(count):
        if index:
            sleep(0.015)
        image = None if index == drop else sample_frame(index, "curve")
        yield index, monotonic(), "generated", image
        if image is None:
            break


def main():
    parser = argparse.ArgumentParser()
    sources = parser.add_mutually_exclusive_group()
    sources.add_argument("--device", type=lambda text: int(text) if text.isdecimal() else text)
    sources.add_argument("--gst")
    sources.add_argument("--video", type=Path)
    parser.add_argument("--frames", type=int, default=24)
    parser.add_argument("--mock-drop", type=int)
    args = parser.parse_args()
    if args.frames < 2:
        parser.error("--frames must be at least 2")
    if args.video:
        source = video_frames(args.video)
    elif args.device is not None or args.gst:
        source = live_frames(args.device, args.gst, args.frames)
    else:
        source = simulated(args.frames, args.mock_drop)
    output = Path("output")
    output.mkdir(exist_ok=True)
    good = []
    try:
        with (output / "capture.csv").open("w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["frame", "stamp_s", "clock_source", "status", "width", "height"])
            for index, stamp, clock, frame in source:
                if index >= args.frames:
                    break
                if frame is None:
                    writer.writerow([index, stamp, clock, "lost", "", ""])
                    print("Capture failed or mock loss injected")
                    break
                if not good:
                    save_image(output / "first_frame.png", frame)
                good.append(stamp)
                writer.writerow([index, stamp, clock, "ok", frame.shape[1], frame.shape[0]])
    finally:
        source.close()
    if len(good) > 1 and good[-1] > good[0]:
        print(f"{len(good)} frames, {(len(good)-1)/(good[-1]-good[0]):.2f} frames/s in source clock")


if __name__ == "__main__":
    main()
