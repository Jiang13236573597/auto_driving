# Lesson 10 · 预训练目标检测与视频输出

把一帧道路画面变成检测框，并留下可画图、可评估的结构化结果。

## 流程图

```mermaid
flowchart LR
    n0["解码道路录像"]
    n1["YOLOv8n 推理"]
    n2["提取类别、分数和框"]
    n3["画框并写 JSONL"]
    n0 --> n1 --> n2 --> n3
```

解码道路录像 → YOLOv8n 推理 → 提取类别、分数和框 → 画框并写 JSONL。

## 知识点

### 分类、检测和分割

分类给整张图标签，检测给每个实例的位置和类别，分割给像素级区域。检测结果中 `xyxy` 是左上与右下角，`class_id` 对应训练类别表，`score` 用于筛选或排序。

### 预训练权重和输入

YOLOv8n 是 COCO 检测模型。本课先调用其高层预测接口，省去自行实现预处理。读真实录像时选含车、人和自行车的白天片段。骑行者可能以 `person` 与 `bicycle` 两个类别分别呈现。

### 日志接口

每行 JSON 有帧号、媒体时间及框列表。某帧无框时写空数组，表示运行完但未检出。建议把权重、模型版本、分辨率和阈值一起记录，便于之后重现。

## 代码示例

```python
from ultralytics import YOLO

model = YOLO('yolov8n.pt', task='detect')
result = model.predict('../lesson2/output/frame_000.png', imgsz=640, conf=0.25, device='cpu')[0]
for xyxy, score, cls in zip(result.boxes.xyxy, result.boxes.conf, result.boxes.cls):
    print(xyxy.tolist(), float(score), result.names[int(cls)])
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

在已有适配 PyTorch 的环境安装 YOLO 工具。该工具依赖 `opencv-python`。若 Lesson 01 的虚拟环境装的是 `opencv-python-headless`，先卸载这个版本，再安装 `opencv-python`，两个包提供同名的 `cv2` 模块。可事先准备 `yolov8n.pt` 本地权重。传名称时，Ultralytics 可能首次在线获取权重。合成道路没有车辆，适合做输入与空结果检查。

```bash
python3 -m pip install 'ultralytics>=8.3,<9'
python3 practice.py --weights /path/to/yolov8n.pt --video /path/to/road.mp4 --limit 30 --confidence 0.25
python3 practice.py --weights /path/to/yolov8n.pt
```

### 验收与动手修改

- 选三帧检查框是否与真实物体贴合。确认图上的框和 `detections.jsonl` 的类别与坐标一致。
- 分别以 `--confidence 0.25` 和 `--confidence 0.5` 运行，比较小目标与背景误检的变化。后续评估低阈值时，预测阶段也要用足够低的门槛。

## 相关代码

- 视频推理、框与标签绘制、JSONL 记录。 [practice.py](practice.py)

## 外部资料摘要

- 官方文档区分检测、分割等任务和不同规模的权重。选择检测权重可以按图像输出类别、分数与框，较小模型适合先验证流程。 [Ultralytics YOLOv8](https://docs.ultralytics.com/models/yolov8)

下一课。 [Lesson 11](../lesson11/README.md)
