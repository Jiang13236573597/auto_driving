# Lesson 01 · 认识 Jetson 并保存第一帧

从 Orin Nano Super 的实际环境出发，保存一张可复查的图像。你会遇到的智驾数据流是传感器采集、感知、定位、规划、控制，以及执行结果反馈。前两阶段先建立可回放的感知输入。

全套 38 课按目录编号阅读。阶段入口依次为视觉基础、检测与部署、ROS 2 与定位、规划控制、低速小车。 [Lesson 01](../lesson1/README.md) · [Lesson 09](../lesson9/README.md) · [Lesson 17](../lesson17/README.md) · [Lesson 24](../lesson24/README.md) · [Lesson 32](../lesson32/README.md)

## 流程图

```mermaid
flowchart LR
    n0["读取板卡环境"]
    n1["检查 Python 与图像库"]
    n2["读入或生成一帧"]
    n3["保存 PNG 并核对"]
    n0 --> n1 --> n2 --> n3
```

读取板卡环境 → 检查 Python 与图像库 → 读入或生成一帧 → 保存 PNG 并核对。

## 知识点

### Jetson Linux 与 JetPack

Jetson Linux 提供内核、板级驱动和 Ubuntu 用户空间。JetPack 将这些能力和 CUDA、TensorRT 等组件配套发布。`uname -m` 在 Jetson 通常返回 `aarch64`，因此依赖要选对应架构和系统版本。`nvidia-jetpack` 是元包，只安装部分组件时它可能查不到，可继续检查 `nvidia-l4t-core` 和 `/etc/nv_tegra_release`。

### 两套课程环境

JetPack 6.2 系列使用 Ubuntu 22.04，后续配 ROS 2 Humble。支持 Orin Nano 的 JetPack 7.2 系列使用 Ubuntu 24.04，后续配 ROS 2 Jazzy。先记录已安装版本。Python 图像练习可以先在 Mac 或其他 Linux 上做，TensorRT 和相机部分需要在设备上验证。

### 一帧是什么

OpenCV 解码彩色图像后得到形状为 `(H,W,3)` 的数组，类型通常为 `uint8`，三通道顺序是 B、G、R。`cv2.imread` 返回 `None` 时，先查路径、格式和读取权限。`cv2.imwrite` 的布尔返回值可区分成功和写入失败。

## 代码示例

```python
import cv2

image = cv2.imread('road.png', cv2.IMREAD_COLOR)
if image is None:
    raise ValueError('road.png 无法读取')
print(image.shape, image.dtype)
if not cv2.imwrite('first_frame.png', image):
    raise OSError('写入失败')
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

在已进入 Ubuntu 的 Jetson 上，可先使用系统 OpenCV。系统包安装完成后，用 `/usr/bin/python3 practice.py` 运行。

```bash
sh check_env.sh
sudo apt update
sudo apt install python3-opencv python3-numpy
/usr/bin/python3 practice.py
# 有自己的图像时
/usr/bin/python3 practice.py --input /path/to/road.png
```

也可以用 Python 3.10 或以上版本建立课程虚拟环境，适合在 Mac 上做离线练习。ROS 2 课使用 Ubuntu 系统 Python，这个环境用来运行普通 Python 课。

```bash
python3 -m venv ../.venv
. ../.venv/bin/activate
python3 -m pip install 'opencv-python-headless>=4.8,<5' 'numpy<3'
python3 practice.py
```

### 验收与动手修改

- 打开 `output/first_frame.png`。无输入时应看到一白一黄两条模拟道路标线。形状应为 `(360, 640, 3)`。
- 给 `--input` 一个错误路径，观察失败方式。把 `cv2.line` 的颜色改成 `(255,0,0)`，验证蓝色首先对应 B 通道。
- 若板卡还未启动，先按 NVIDIA 指南确认启动介质和 UEFI 路径，再运行检查脚本。

## 相关代码

- 只读记录系统、架构、软件和磁盘。 [check_env.sh](check_env.sh)
- 生成或读取一帧图像。 [practice.py](practice.py)

## 外部资料摘要

- NVIDIA 指南把准备启动介质、检查 UEFI、安装 Jetson Linux 和首次启动分成几步。7.2 路线使用安装 U 盘，旧固件要先走文档中的 6.x 更新路径，目标系统装在 microSD 或 NVMe。 [Orin Nano 初始设置](https://docs.nvidia.com/jetson/orin-nano-devkit/user-guide/quick_start.html)
- 6.2.3 的 Jetson Linux 36.5.2 使用 Ubuntu 22.04 用户空间，发布页还给出了不同初始系统状态对应的安装入口。 [JetPack 6.2.3](https://developer.nvidia.com/embedded/jetpack-sdk-623)
- 7.2 系列有支持 Jetson Orin 的版本。按开发套件和 JetPack 发行版选配套组件，能避免混装驱动与推理库。 [NVIDIA JetPack 下载](https://developer.nvidia.com/embedded/jetpack/downloads)
- 平台矩阵列出 Ubuntu 22.04/arm64 对 Humble 和 Ubuntu 24.04/arm64 对 Jazzy 的二进制包支持。 [ROS 2 REP-2000](https://reps.openrobotics.org/rep-2000/)

下一课。 [Lesson 02](../lesson2/README.md)
