# Lesson 02 · 逐帧解码录像并记录时间

把视频变成可复查的数据集。每帧都有帧号、图像和标注来源的时间，后续可重跑同一段输入。

## 流程图

```mermaid
flowchart LR
    n0["打开录像"]
    n1["循环解码"]
    n2["记录帧号与时间"]
    n3["抽帧和生成 CSV"]
    n0 --> n1 --> n2 --> n3
```

打开录像 → 循环解码 → 记录帧号与时间 → 抽帧和生成 CSV。

## 知识点

### 容器、编码和帧

AVI、MP4 是容器，MJPEG、H.264 等是编码。`VideoCapture.read()` 将容器中的压缩数据解码为像素矩阵。文件打不开先查路径和后端支持，能打开但无法读首帧还需查实际编码。

### 时间戳的三种含义

录像时间是在媒体时间轴上的位置，文件读取的墙钟耗时是在测处理速度，实时相机的采集时间是物理事件时间。逐帧读取可能比播放快很多。本课优先采纳单调的解码时间，用帧率回退时在 CSV 字段中明记 `fps_estimate`。可变帧率视频使用估算值会累积误差。

### 记录与资源清理

成功读取之后才写入帧号。先验生成样例有 30 帧、10 fps，第 0 帧约 0 秒，第 29 帧约 2.9 秒。`release()` 放进 `finally`，中途出错也会释放文件或摄像头句柄。

## 代码示例

```python
import cv2

video = cv2.VideoCapture('output/straight.avi')
try:
    ok, frame = video.read()
    if not ok:
        raise ValueError('没有可解码的帧')
    print(frame.shape, video.get(cv2.CAP_PROP_POS_MSEC) / 1000)
finally:
    video.release()
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
python3 practice.py --scene curve --out output/curve
python3 practice.py --video /path/to/road.mp4 --out output/real
```

### 验收与动手修改

- 核对 `timestamps.csv` 的帧号从 0 连续递增，抽取 PNG 的帧号和数据行一致。
- 尝试让 `make_video` 以 20 fps 生成相同的 30 帧，核对媒体时长变为约 1.5 秒。换入真实录像后检查 `timestamp_source`。
- 用 KITTI 时可选 `synced+rectified` 的单路前视彩色 PNG。按原始时间戳迭代读图，或编码成固定帧率视频并保留原始时间文件。

## 相关代码

- 后续各课共用的合成路面、视频输入和图像写入。 [video_io.py](video_io.py)
- 抽帧及时间戳练习。 [practice.py](practice.py)

## 外部资料摘要

- 同一个接口可以打开文件、序列或相机。帧率、位置和时间属性取决于后端及源，代码应检测是否能读到有效值。 [OpenCV VideoCapture](https://docs.opencv.org/4.x/d8/dfe/classcv_1_1VideoCapture.html)
- 数据包括 10 Hz 的原始和彩色已校正图像、点云、GPS/IMU、标定和时间文件。同步校正版本用于跨传感器或图像回放，未校正版本可用于畸变和同步练习。 [KITTI Raw Data](https://www.cvlibs.net/datasets/kitti/raw_data.php)

下一课。 [Lesson 03](../lesson3/README.md)
