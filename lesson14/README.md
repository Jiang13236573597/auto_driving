# Lesson 14 · ONNX 导出、图结构与一致性检查

把预训练检测器导出为可在不同推理框架加载的计算图。使用同一张输入比较框坐标和类别分数。

## 流程图

```mermaid
flowchart LR
    n0["加载检测权重"]
    n1["固定输入并规范预处理"]
    n2["导出 ONNX 图"]
    n3["在 ONNX Runtime 执行"]
    n4["和 PyTorch 比较"]
    n0 --> n1 --> n2 --> n3 --> n4
```

加载检测权重 → 固定输入并规范预处理 → 导出 ONNX 图 → 在 ONNX Runtime 执行 → 和 PyTorch 比较。

## 知识点

### ONNX 的角色

ONNX 描述算子图、权重和张量类型，opset 影响算子定义与后端支持。本课固定 batch=1、RGB、NCHW、640×640、float32，像素除以 255。输入张量有误时，即便两边引擎都能执行也会影响结果。

### 为什么保留原始输出

本课导出 `nms=False`，约定 COCO YOLOv8 的原始检测头为 `[1,84,N]`。前四个通道是 `cx,cy,w,h`，后面是 80 类分数。NMS 放在外部，便于统一后处理。其他模型的布局和分数定义可能不同。

### 一致性检查步骤

先确认形状相同，分别测像素尺度的框差异与分数差异，再观察阈值附近的最终框。输入必须共用同一份张量，测试应涵盖非正方形原图、小目标和无目标帧。

## 代码示例

```python
import onnxruntime as ort

session = ort.InferenceSession('yolov8n.onnx', providers=['CPUExecutionProvider'])
for item in session.get_inputs() + session.get_outputs():
    print(item.name, item.shape, item.type)
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 -m pip install onnx onnxruntime
python3 practice.py --weights /path/to/yolov8n.pt --image /path/to/road.png
```

### 验收与动手修改

- 记录导出的实际路径，以终端输出为准。默认通常与权重同目录，目录需要可写。
- 核对输出形状，解释框坐标误差与分数误差为什么分别比较。换一张带车的画面，检查 NMS 后是否仍得到相同数量的框。

## 相关代码

- 共用固定尺寸预处理和 ONNX 原始输出解码。 [yolo_io.py](yolo_io.py)
- 导出并比对 PyTorch 和 ONNX Runtime。 [practice.py](practice.py)

## 外部资料摘要

- 导出支持 ONNX 和 TensorRT 等格式。输入尺寸、动态形状和是否包含 NMS 等参数会改变图的接口，应由部署端共同约定。 [Ultralytics 导出格式说明](https://docs.ultralytics.com/modes/export)

下一课。 [Lesson 15](../lesson15/README.md)
