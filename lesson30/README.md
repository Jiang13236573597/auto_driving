# Lesson 30 · 接通视觉循线与 ROS 2 仿真闭环

把虚拟相机、视觉、行为决策、转向控制和车辆模型接起来。先跑一致可重复的单进程版本，再观察 ROS 2 消息驱动版本。

## 流程图

```mermaid
flowchart LR
    n0["车辆当前位置与航向"]
    n1["渲染新相机帧"]
    n2["提取并发布车体路径"]
    n3["计算速度和转角"]
    n4["更新下一时刻位姿"]
    n0 --> n1 --> n2 --> n3 --> n4
    n4 -->|下一帧| n0
    meters["独立的仿真测距"] --> n3
```

车辆当前位置与航向 → 渲染新相机帧 → 提取并发布车体路径 → 计算速度和转角 → 更新下一时刻位姿。

## 知识点

### 什么使回路闭合

虚拟相机按当前位姿渲染画面，感知输出影响速度和转向，控制更新车辆状态，状态又改变下一帧。依次播放固定录像可测感知一致性，仿真闭环则可测实际决策对后续输入的影响。

### 接口及单位

ROS 图像是 `/course/sim_image`，路径 `/course/sim_path` 为 `nav_msgs/Path`，各点位于 `base_link`，源戳沿用图像时间。`/course/sim_cmd` 使用 m/s 和 rad/s 的 `TwistStamped`。转向转换 `yaw_rate=v*tan(delta)/L`，仿真端检查命令时间后反算转角。

### 两种参考输入

默认 `vision` 走图像路径。`map` 模式提供已知世界参考线，经车辆位姿变换后可用来单独验证控制。障碍场景从仿真测距话题取得距离，图像检测框留作独立感知输出。定步长版可稳定复现，ROS 通信版可观察实际队列和调度。

## 代码示例

```python
from closed_loop import run

records, preview = run('curve')
first, last = records[0], records[-1]
print(first['error_m'], last['error_m'], last['reason'])
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

离线只需 Python、NumPy 和 OpenCV。ROS 2 多进程版需要已加载对应的 ROS 环境和 Linux 系统 Python。运行仿真一段后按 Ctrl+C 停止。

```bash
python3 practice.py --scenario curve
python3 practice.py --scenario curve --mode map
ros2 launch ./sim.launch.py scenario:=curve
# 另一个 ROS 终端观察输出
ros2 topic echo /course/sim_status
ros2 topic hz /course/sim_path
```

### 验收与动手修改

- 看 `curve_vision.svg`，初始有偏差，进入稳定段后中心误差应明显降低。用 `vision` 和 `map` 的 CSV 比较前几秒的转角。
- 将 ROS launch 的 `scenario` 改成 `lost_lane` 或 `obstacle`，观察 `sim_status`，并对照 `sim_cmd` 的速度。

## 相关代码

- 共用控制逻辑及固定步长仿真。 [closed_loop.py](closed_loop.py)
- 离线项目入口。 [practice.py](practice.py)
- 模拟器、感知和控制三个 ROS 2 节点。 [ros2_demo.py](ros2_demo.py)
- 同时启动仿真角色。 [sim.launch.py](sim.launch.py)

下一课。 [Lesson 31](../lesson31/README.md)
