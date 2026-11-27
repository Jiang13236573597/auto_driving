from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
for name in ("lesson2", "lesson21"):
    sys.path.insert(0, str(root / name))
from sim_camera import image_to_path, render
from vehicle import Pose
from video_io import save_image


def main():
    for name, pose in [
        ("center", Pose(1.3, 0, 0)),
        ("left", Pose(1.3, 0.15, 0)),
        ("turned", Pose(1.3, 0, 0.16)),
    ]:
        image = render(pose, straight=True)
        save_image(Path("output") / f"{name}.png", image)
        path = image_to_path(image)
        assert path
        print(f"{name}: first center point {path[0]}")
    assert image_to_path(render(Pose(1.3, 0.15, 0), straight=True))[0][1] < -0.10
    assert not image_to_path(render(Pose(), hidden=True))


if __name__ == "__main__":
    main()
