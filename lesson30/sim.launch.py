from pathlib import Path
import sys

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    demo = str(Path(__file__).with_name("ros2_demo.py"))
    scenario = LaunchConfiguration("scenario")
    return LaunchDescription([
        DeclareLaunchArgument("scenario", default_value="curve"),
        ExecuteProcess(cmd=[sys.executable, demo, "sim", "--scenario", scenario], output="screen"),
        ExecuteProcess(cmd=[sys.executable, demo, "vision"], output="screen"),
        ExecuteProcess(cmd=[sys.executable, demo, "control"], output="screen"),
    ])
