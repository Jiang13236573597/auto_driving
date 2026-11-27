from math import sin, sqrt
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson21"))
from plot_svg import plot
from vehicle import Pose, advance
from pursuit import select_target, steering_for_point, to_body


def reference(x):
    return 0.40 * sin(x / 1.15)


def run(lookahead):
    pose = Pose(0, 0.32, 0)
    track = [(pose.x, pose.y)]
    path = [(x / 20, reference(x / 20)) for x in range(200)]
    for _ in range(360):
        ahead = [to_body(pose, point) for point in path if pose.x - 0.1 <= point[0] <= pose.x + 2]
        target = select_target(ahead, lookahead)
        steering = steering_for_point(*target) if target else None
        if steering is None:
            break
        pose = advance(pose, 0.42, steering, 0.32, 0.05)
        track.append((pose.x, pose.y))
    rms = sqrt(sum((y - reference(x)) ** 2 for x, y in track) / len(track))
    print(f"lookahead={lookahead:.2f} m: RMS y residual={rms:.3f} m")
    return track


def main():
    traces = {f"Ld {value}": run(value) for value in (0.35, 0.65, 1.10)}
    traces["reference"] = [(i / 20, reference(i / 20)) for i in range(160)]
    plot("output/pursuit.svg", traces, "x [m]", "y [m]", equal_scale=True)
    executable = Path("output/pursuit_cpp")
    if shutil.which("c++"):
        source = Path(__file__).with_name("pursuit.cpp")
        subprocess.run(["c++", "-std=c++17", "-Wall", "-Wextra", str(source), "-o", str(executable)],
                       check=True)
        for target in ((0.8, 0.0), (0.8, 0.25), (0.8, -0.25), (0.05, 0.05)):
            native = float(subprocess.check_output([str(executable), *map(str, target)]))
            assert abs(native - steering_for_point(*target)) < 1e-9
        print("Python/C++ parity verified on four target points.")


if __name__ == "__main__":
    main()
