# Lesson 37 · 封闭场地低速视觉循线

把虚拟输入换成实测地面几何和摄像头，先核对影子日志，再逐步验证低速循线。

## 流程图

```mermaid
flowchart LR
    n0["实时图像和标定"]
    n1["从地面等距采样"]
    n2["白黄两侧合成中线"]
    n3["互锁和 Pure Pursuit"]
    n4["记录命令或发送给底盘"]
    n0 --> n1 --> n2 --> n3 --> n4
```

实时图像和标定 → 从地面等距采样 → 白黄两侧合成中线 → 互锁和 Pure Pursuit → 记录命令或发送给底盘。

## 知识点

### 赛道和车体坐标

在平整封闭区域用白色左线和黄色右线标出短直道与缓弯。测量两色胶带中心距、轴距和车身宽度。先用地面采样区检查标定能覆盖约 0.30–1.25 m 的前视范围。`real_lane.py` 用查表做地面采样，在线验证颜色与轨道宽度。

### 从影子到低速

默认 `mock` 使用合成相机并注入丢线；给真实相机和标定时进入 `shadow`，只计算指令。接真实底盘前完成 Lesson 34–36 的台架验收，确认实体急停可触达、车辆与路线宽度留足余量。先短直道，观察舵角与实际转向，再试缓弯。

### 可选串口适配

只有显式提供串口和使能参数才可能发命令，且首帧须有有效路径并得到控制器的 `ACK ARM`。串口写入失败时记录 `link_lost` 并退出，脚本结束尝试发送 STOP。日志中的零速是软件期望，链路中断时实际停车由底盘的独立看门狗完成。通用程序使用课程协议，实际硬件需按厂商接口适配并实测。

## 代码示例

```python
from real_lane import GroundLane
from practice import select_target, steering_for_point

def angle_from_calibrated_frame(image, calibration_path):
    path = GroundLane(calibration_path, expected_width=0.84).find(image)
    target = select_target(path, lookahead=0.65)
    return None if target is None else steering_for_point(*target)
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

默认先运行生成场景，再运行相机影子模式。`--width-m` 与 `--wheelbase-m` 替换为实际测量值。真实驱动联调需要在同一 Python 环境安装 `pyserial`，Ubuntu 系统 Python 可用 `python3-serial` 软件包。底盘要先适配课程协议并通过台架验证，再在封闭场地加入 `--serial /dev/实际设备 --enable-actuation`。

```bash
python3 practice.py
python3 practice.py --device 0 --calibration ../lesson33/output/calibration.npz \
  --width-m 0.84 --wheelbase-m 0.32 --speed-m-s 0.12
```

### 验收与动手修改

- 看 `drive.csv`，模拟日志在 `lane_missing` 后给出零速与零转角，随后回到 `waiting_enable`。
- 影子运行中把车向左侧轻移，检查转向使它回到中心，并测处理耗时与相机缓冲。
- 实车以测量结果为准。用场外固定机位或地面标记记录横向偏差、车体边界和实际停车距离，保留软件日志供下一课复盘。

## 相关代码

- 像素地面采样与真实标线提取。 [real_lane.py](real_lane.py)
- 可替换的课程串口传输层。 [serial_drive.py](serial_drive.py)
- 默认模拟、真实影子和可选底盘连接。 [practice.py](practice.py)

下一课。 [Lesson 38](../lesson38/README.md)
