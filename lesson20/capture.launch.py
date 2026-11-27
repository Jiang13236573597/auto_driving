from pathlib import Path
import sys

from launch import LaunchDescription
from launch.actions import ExecuteProcess


def generate_launch_description():
    root = Path(__file__).resolve().parents[1]
    return LaunchDescription([
        ExecuteProcess(cmd=[sys.executable, str(root / "lesson17/practice.py"), "publisher"],
                       output="screen"),
        ExecuteProcess(cmd=[sys.executable, str(root / "lesson18/practice.py")], output="screen"),
    ])
