# Lesson 13 · 跨帧匹配与目标轨迹

给跨帧出现的同一物体分配 ID，观察遮挡和交汇会如何影响它。

## 流程图

```mermaid
flowchart LR
    n0["输入当前检测框"]
    n1["计算跨帧同类 IoU"]
    n2["一对一贪心匹配"]
    n3["维护轨迹与超时"]
    n4["绘制中心轨迹"]
    n0 --> n1 --> n2 --> n3 --> n4
```

输入当前检测框 → 计算跨帧同类 IoU → 一对一贪心匹配 → 维护轨迹与超时 → 绘制中心轨迹。

## 知识点

### 检测和关联

检测在每一帧独立发生，跟踪尝试将多个检测关联成同一物体轨迹。课程用上一框与当前框的 IoU。匹配要一对一，优先处理 IoU 高的组合。

### 轨迹寿命与遮挡

给暂时未出现的轨迹保留有限帧数。短遮挡能保持 ID，过长就释放。帧率变化时应考虑用持续时间。两辆车交汇时，同类框很近，IoU 可能匹配到另一辆车。

### 下一步改良

可先根据速度预测框位置，再用预测位置匹配。更多目标时可用全局分配优化总关联代价，再加外观向量处理相互遮挡。跟踪速度由图像像素得到，米每秒需要地面或深度测量。

## 代码示例

```python
from practice import Tracker

tracker = Tracker()
for f in range(3):
    boxes = [{'xyxy': [20+2*f, 40, 48+2*f, 70], 'class_id': 2, 'score': 0.9}]
    print(tracker.update(f, boxes)[0]['track_id'])
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
python3 practice.py --max-gap 0
python3 practice.py --detections ../lesson10/output/detections.jsonl
```

### 验收与动手修改

- 打开 `tracks.svg`，横轴是帧，纵轴是目标框中心的横坐标。找出两辆合成交汇车可能发生 ID 切换的位置。
- 让合成目标每帧移动 18 像素，观察匹配阈值和保留时间变化的影响。

## 相关代码

- 基于 IoU 的多目标关联、JSONL 和轨迹图。 [practice.py](practice.py)

下一课。 [Lesson 14](../lesson14/README.md)
