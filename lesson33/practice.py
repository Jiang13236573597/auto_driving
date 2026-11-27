import argparse
import glob
from pathlib import Path

import numpy as np

from calibration import fit_ground, load_points, project, rectify_points, solve_intrinsics


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="mode")
    intrinsics = sub.add_parser("intrinsics")
    intrinsics.add_argument("pattern", help="Quoted image glob")
    intrinsics.add_argument("--corners", nargs=2, type=int, default=(9, 6))
    intrinsics.add_argument("--square-m", type=float, required=True)
    ground = sub.add_parser("ground")
    ground.add_argument("--intrinsics", required=True, type=Path)
    ground.add_argument("--fit", required=True, type=Path)
    ground.add_argument("--validate", required=True, type=Path)
    args = parser.parse_args()
    output = Path("output")
    output.mkdir(exist_ok=True)
    if args.mode == "intrinsics":
        camera, distortion, size, error, per_view = solve_intrinsics(
            sorted(glob.glob(args.pattern)), tuple(args.corners), args.square_m
        )
        np.savez(output / "intrinsics.npz", camera_matrix=camera, distortion=distortion, size=size)
        print(f"Global reprojection RMS: {error:.3f} px")
        for path, view_error in per_view:
            print(f"{path}: {view_error:.3f} px")
        return
    if args.mode == "ground":
        fit_pixels, fit_meters = load_points(args.fit)
        check_pixels, check_meters = load_points(args.validate)
        with np.load(args.intrinsics) as payload:
            camera, distortion, size = [payload[key] for key in ("camera_matrix", "distortion", "size")]
        homography = fit_ground(rectify_points(fit_pixels, camera, distortion), fit_meters)
        estimates = project(homography, rectify_points(check_pixels, camera, distortion))
        np.savez(output / "calibration.npz", camera_matrix=camera, distortion=distortion,
                 size=size, pixel_to_ground=homography)
    else:
        meters = np.array([[0.4, -0.3], [0.4, 0.3], [1.6, 0.35], [1.6, -0.35],
                           [0.7, 0.10], [1.1, -0.15]])
        forward, left = meters.T
        pixels = np.column_stack((320 - 330 * left / forward, 110 + 330 * 0.23 / forward))
        estimates = project(fit_ground(pixels[:4], meters[:4]), pixels[4:])
        check_meters = meters[4:]
        assert np.max(abs(estimates - check_meters)) < 1e-6
    for actual, predicted in zip(check_meters, estimates):
        print(f"target {actual}, estimated {predicted}, error={np.linalg.norm(predicted-actual):.4f} m")


if __name__ == "__main__":
    main()
