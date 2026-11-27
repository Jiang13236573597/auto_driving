import argparse
import csv
from pathlib import Path

from video_io import make_video, save_image, video_frames


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", type=Path)
    parser.add_argument("--scene", choices=["straight", "curve", "occluded", "shadow"],
                        default="straight")
    parser.add_argument("--out", type=Path, default=Path("output"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    source = args.video
    if source is None:
        source = args.out / f"{args.scene}.avi"
        make_video(source, args.scene)
    count = 0
    with (args.out / "timestamps.csv").open("w", newline="") as file:
        rows = csv.writer(file)
        rows.writerow(["frame", "seconds", "timestamp_source", "width", "height"])
        for index, stamp, clock, frame in video_frames(source):
            height, width = frame.shape[:2]
            rows.writerow([index, f"{stamp:.6f}", clock, width, height])
            if index % 10 == 0:
                save_image(args.out / f"frame_{index:03d}.png", frame)
            count += 1
    if count == 0:
        raise ValueError("Video contained no decodable frames")
    print(f"Decoded {count} frames; see {args.out / 'timestamps.csv'}")


if __name__ == "__main__":
    main()
