# Lesson 17 · ROS 2 节点、话题与图像消息

在 Jetson 上建立由发布者和订阅者组成的图像管线。以后录像、仿真和相机都能通过同一类型提供图像。

## 流程图

```mermaid
flowchart LR
    n0["合成道路图像"]
    n1["打包 Image 消息"]
    n2["发布 ROS 2 话题"]
    n3["订阅并验证图像"]
    n0 --> n1 --> n2 --> n3
```

合成道路图像 → 打包 Image 消息 → 发布 ROS 2 话题 → 订阅并验证图像。

## 知识点

### 计算图与工作空间

节点是计算图中的参与者。话题是异步消息流，发布者和订阅者使用相同的名字及消息类型建立连接。课程先用 `rclpy` 直接运行脚本，Lesson 26 再用 `colcon` 构建有清单的 ROS 2 工程。改变 `ROS_DOMAIN_ID` 会把本地实验移到不同的发现域。

### Image 消息如何打包

`header` 同时含时间戳和坐标系名。`height`、`width`、`encoding` 描述布局，`step` 是每行字节数。本课 `bgr8` 紧密排列时 `step=width*3`。其他相机可能行尾填充，或者发布 `rgb8` 和 `mono8`，在转换时应检查这些字段。

### Linux 与 Python 环境

ROS 2 的 Python 扩展与分发包指定的系统 Python 配套。JetPack 6.2 使用 Humble，7.2 使用 Jazzy。若 ROS 环境与之前的 Python 虚拟环境不兼容，用 Ubuntu 系统 Python 和 apt 的 `python3-opencv`、`python3-numpy`。

## 代码示例

```python
from ros_image import to_image
import numpy as np
from builtin_interfaces.msg import Time

image = np.zeros((20, 32, 3), np.uint8)
message = to_image(image, Time(sec=10), 'camera_optical')
assert message.step == 96 and len(message.data) == 1920
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

先照本机版本的官方安装页完成 ROS 2 软件源和 `ros-<发行版>-ros-base` 安装。以下命令在两个终端分别执行，`jazzy` 按已安装发行版替换为 `humble`。

```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=22
/usr/bin/python3 practice.py publisher
# 第二个终端先执行相同 source 和 export
/usr/bin/python3 practice.py subscriber
# 第三个终端使用相同 ROS 环境
ros2 topic info /course/image -v
ros2 topic hz /course/image
```

### 验收与动手修改

- 订阅端应生成 `output/received.png`，尺寸 640×360。`ros2 topic hz` 的均值应接近设置的 10 Hz，并受运行速度影响。
- 改一个终端的 `ROS_DOMAIN_ID` 验证发现范围，再恢复设置。打印 `encoding` 和 `step` 并与消息结构核对。

## 相关代码

- 本课用的紧密排列图像编码和解码。 [ros_image.py](ros_image.py)
- 发布者与订阅者。 [practice.py](practice.py)

## 外部资料摘要

- 用 Ubuntu 24.04 的 ROS 2 软件源安装二进制包，之后在每个需要运行 ROS 的终端加载环境脚本。 [ROS 2 Jazzy 官方安装](https://github.com/ros2/ros2_documentation/blob/jazzy/source/Installation/Ubuntu-Install-Debs.rst)
- Humble 对应 Ubuntu 22.04 的官方 apt 路线。`ros-base` 提供基础通信与命令工具，其他包按实验安装。 [ROS 2 Humble 官方安装](https://github.com/ros2/ros2_documentation/blob/humble/source/Installation/Ubuntu-Install-Debs.rst)

下一课。 [Lesson 18](../lesson18/README.md)
