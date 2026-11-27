# Lesson 19 · 坐标系统一与 TF2 变换

把在相机坐标中测得的点转换到车体，再解释全局地图、局部里程计和车体之间的关系。

## 流程图

```mermaid
flowchart LR
    n0["相机光学坐标的点"]
    n1["按轴方向旋转"]
    n2["加相机安装平移"]
    n3["核对车体坐标"]
    n4["发布静态 TF"]
    n0 --> n1 --> n2 --> n3 --> n4
```

相机光学坐标的点 → 按轴方向旋转 → 加相机安装平移 → 核对车体坐标 → 发布静态 TF。

## 知识点

### 轴方向、单位与正号

`base_link` 通常 x 前、y 左、z 上。相机光学坐标 x 右、y 下、z 前。课程的相机面向正前时，旋转把 `(x,y,z)` 变成 `(z,-x,-y)`，再加相机原点在车体系中的偏移。长度用米，角度用弧度，默认右手系。

### map、odom 和 base_link

`odom` 应连续，长期可漂移，适合连续控制。全局 `map` 可用定位结果修正，因此允许跳变。通常链为 `map → odom → base_link → camera_optical`，各节点共同维护时要确认每条边的负责方。

### 静态与动态 TF

固定装配关系可以由 `/tf_static` 提供，车辆位姿随时间变化走动态 TF。查变换时使用测量的时间戳，按“目标帧、源帧”顺序查。把一个已知点往两个方向分别变换，能发现旋转方向、平移符号和父子帧填反的问题。

## 代码示例

```python
from practice import optical_to_base
print(optical_to_base((0.2, 0.1, 2.0)))
# 相机右边 0.2 m 在车体系是左向坐标 -0.2 m
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
/usr/bin/python3 practice.py --broadcast
# 另一个 ROS 终端
ros2 run tf2_ros tf2_echo base_link camera_optical
```

### 验收与动手修改

- 数值结果应接近 `(2.15,-0.2,0.22)` m。核对 TF 的平移为 `(0.15,0,0.32)`。
- 交换查询顺序，解释为什么逆变换的平移不能只把三个分量原地取反。练习用 TF2 在图像时间转换一个点。

## 相关代码

- 纯 Python 坐标变换和 ROS 2 静态广播。 [practice.py](practice.py)

## 外部资料摘要

- 定义 SI 单位、车体与光学坐标轴方向以及右手坐标惯例，使不同模块对正方向有共同理解。 [REP-103](https://reps.openrobotics.org/rep-0103/)
- 定义移动平台的 `base_link`、`odom` 和 `map` 语义。连续局部估计与长期全局稳定性由不同帧承担。 [REP-105](https://reps.openrobotics.org/rep-0105/)
- TF2 维护随时间变化的坐标关系缓冲，并按源帧、目标帧和指定时刻查询转换。 [ROS 2 TF2](https://github.com/ros2/ros2_documentation/blob/jazzy/source/Concepts/Intermediate/About-Tf2.rst)

下一课。 [Lesson 20](../lesson20/README.md)
