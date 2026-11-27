# Lesson 32 · USB 或 CSI 实时相机采集

把录像帧换成真实摄像头输入，记录实际采集频率、帧尺寸与断流。未买相机时，先用内置回放和断流注入做完软件练习。

## 流程图

```mermaid
flowchart LR
    n0["选定相机输入和后端"]
    n1["打开流并检查首帧"]
    n2["记录图像与时间"]
    n3["检测断流"]
    n4["释放设备"]
    n0 --> n1 --> n2 --> n3 --> n4
```

选定相机输入和后端 → 打开流并检查首帧 → 记录图像与时间 → 检测断流 → 释放设备。

## 知识点

### USB 和 CSI 的区别

USB UVC 通常走 Linux V4L2，可用设备索引或 `/dev/video*` 打开。CSI 依赖模组、排线、载板和对应驱动，使用支持 Argus 的模组时可通过 `nvarguscamerasrc` 与 GStreamer。先用独立工具确认能采集，再调 Python 后端。

### 分辨率、格式和缓冲

相机宣称的帧率与实际读取速度可能不同。格式转换、MIPI/GStreamer 管线和排队都会增加延迟。记录实际 `frame.shape` 与时间间隔。代码用主机单调时间标记 `read()` 返回时刻，测源曝光到应用的延迟还需设备时间戳或独立实验。

### 断流和阻塞

单次 `read()` 可能返回失败，也可能阻塞。用 `--mock-drop` 练习显式失败；实车依靠独立底盘超时保护发生在 Python 阻塞时的情形。生产验证时测出排队旧帧的上限，确认驱动会处理丢帧。

## 代码示例

```python
from capture import open_camera, read_camera

with open_camera(device=0) as camera:
    returned_at, frame = read_camera(camera)
    if frame is None:
        raise RuntimeError('相机未返回有效画面')
    print(returned_at, frame.shape)
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
# 开发板没有相机时
python3 practice.py --mock-drop 8
python3 practice.py --video ../lesson2/output/straight.avi
# USB 相机，Linux 如有 v4l-utils 可先看设备
v4l2-ctl --list-devices
/usr/bin/python3 practice.py --device /dev/video0
# CSI 示例。模组支持的尺寸和帧率需按设备实际值调整
/usr/bin/python3 -c 'import cv2; print(cv2.getBuildInformation())' | grep GStreamer
/usr/bin/python3 practice.py --gst \
  'nvarguscamerasrc ! video/x-raw(memory:NVMM),width=1280,height=720,format=NV12,framerate=30/1 ! nvvidconv ! video/x-raw,format=BGRx ! videoconvert ! video/x-raw,format=BGR ! appsink max-buffers=1 drop=true sync=false'
```

### 验收与动手修改

- 确认 `capture.csv` 的 `clock_source` 与输入对应。使用 `--mock-drop 8` 时第 8 帧应是 `lost`，之前有 8 行成功数据。
- USB 或 CSI 采集时，先检查 OpenCV 是否有目标后端，再在稳定光照下测帧率。比较两种分辨率，留出实际输入尺寸供标定使用。

## 相关代码

- V4L2/GStreamer 设备和统一读取接口。 [capture.py](capture.py)
- 相机、生成帧、录像与断流记录。 [practice.py](practice.py)

## 外部资料摘要

- 文档给出了用 Argus 源接入 CSI、指定 NVMM 格式和用 Jetson 插件转换图像的例子。Python 接 `appsink` 时还需符合 OpenCV 能接收的像素布局。 [NVIDIA Jetson Linux 39.2 GStreamer](https://docs.nvidia.com/jetson/archives/r39.2/DeveloperGuide/SD/Multimedia/AcceleratedGstreamer.html)
- JetPack 6 对应文档按平台描述加速插件和相机采集。实际可选模式由模组驱动与 Jetson 软件版本决定。 [NVIDIA Jetson Linux 36.4 GStreamer](https://docs.nvidia.com/jetson/archives/r36.4.3/DeveloperGuide/SD/Multimedia/AcceleratedGstreamer.html)

下一课。 [Lesson 33](../lesson33/README.md)
