import argparse
from pathlib import Path

from closed_loop import run
from reporting import save_records


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", choices=["straight", "curve", "lost_lane",
                                               "drop_frames", "delay", "obstacle"], default="curve")
    parser.add_argument("--mode", choices=["vision", "map"], default="vision")
    parser.add_argument("--out", type=Path, default=Path("output"))
    args = parser.parse_args()
    if args.mode == "map" and args.scenario not in ("straight", "curve", "obstacle"):
        parser.error("Vision faults require --mode vision")
    rows, image = run(args.scenario, use_map=args.mode == "map")
    save_records(args.out, args.scenario, rows, image, args.mode)
    final = rows[-1]
    print(f"{args.mode}/{args.scenario}: x={final['x_m']:.2f} m,"
          f" e_y={final['error_m']:.3f} m, reason={final['reason']}")


if __name__ == "__main__":
    main()
