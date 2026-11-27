# Lesson 18 · 感知接入 ROS 2，理解 QoS 和延迟

订阅图像，发布车道状态和可选目标检测输出，并测量队列带来的延迟。

## 流程图

```mermaid
flowchart LR
    n0["读取带时间的图像"]
    n1["按 QoS 等待消息"]
    n2["运行车道线与可选检测"]
    n3["发布保留源时间的结果"]
    n0 --> n1 --> n2 --> n3
```

读取带时间的图像 → 按 QoS 等待消息 → 运行车道线与可选检测 → 发布保留源时间的结果。

## 知识点

### 历史深度与实时性

`KEEP_LAST` 的深度限制可保留的历史样本数。处理速度低于采集速度时，队列更长能保留更多消息，也可能让处理落后。实时感知常把新鲜度放在第一位，详细离线记录可以采用不同的策略。

### 可靠性匹配

`reliable` 尝试可靠交付，`best_effort` 允许丢帧。发布者只提供 best effort 时，要求 reliable 的订阅者可能收不到消息。无数据时用 `ros2 topic info -v` 看实际 QoS。

### 证据时间和接收时间

`header.stamp` 描述图像时间，本节点沿用它。`arrival_age_ms` 用接收时的 ROS 时钟减源戳，可暴露积压。日志跨设备时需要时钟同步；bag 历史戳与当前系统时钟相减会得到很大的差。教学用 JSON 装在 `String` 内，Lesson 30 使用自带时间和坐标系的 `Path`。

## 代码示例

```python
from rclpy.qos import QoSProfile, ReliabilityPolicy

qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
# 将 qos 传给 create_subscription；发布端 QoS 可用 ros2 topic info -v 查看。
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

纯 Python 可先运行队列模型。随后启动 Lesson 17 的发布者，再在 ROS 环境运行本课脚本。

```bash
python3 practice.py --offline --depth 3
/usr/bin/python3 practice.py --work-ms 180 --depth 1 --best-effort
# 另一个终端观察
ros2 topic echo /course/lane_status
# 对比时先停止上一进程，再运行深队列版本
/usr/bin/python3 practice.py --work-ms 180 --depth 10
# 可选检测分支，在能导入 ROS 与 Ultralytics 的同一个环境中
/usr/bin/python3 practice.py --weights /path/to/yolov8n.pt
```

### 验收与动手修改

- 比较浅队列和深队列的 `arrival_age_ms`，同时记录实际消息频率。离线模型展示排队规律，实测还会受调度与中间件影响。
- 遮掉图像中的一侧标线，检查车道状态由 `valid:true` 变为 `valid:false`。可选检测输出使用相同源时间戳。

## 相关代码

- 排队模型、ROS 2 感知和延迟测量。 [practice.py](practice.py)

## 外部资料摘要

- ROS 2 把历史和深度、交付可靠性、持久性等作为独立策略。订阅者请求与发布者提供的组合决定能否通信。传感器可选择更关注实时性的配置。 [ROS 2 QoS 官方文档](https://github.com/ros2/ros2_documentation/blob/jazzy/source/Concepts/Intermediate/About-Quality-of-Service-Settings.rst)

下一课。 [Lesson 19](../lesson19/README.md)
