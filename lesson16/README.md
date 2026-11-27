# Lesson 16 · 感知流水线合并与性能复盘

用同一段录像串联车道线和目标检测，产出一份可比较的分段性能报告。

## 流程图

```mermaid
flowchart LR
    n0["视频解码"]
    n1["车道线处理"]
    n2["检测预处理与推理"]
    n3["解码框与 NMS"]
    n4["日志、叠加视频和性能统计"]
    n0 --> n1 --> n2 --> n3 --> n4
```

视频解码 → 车道线处理 → 检测预处理与推理 → 解码框与 NMS → 日志、叠加视频和性能统计。

## 知识点

### 固定比较条件

选择同一录像、输入尺寸、模型、帧数和精度，分别跑 ONNX CPU 和 TensorRT。只有输入一致时，模型延时差异才能和后端变化对应。内置样例走车道线模式，验证视频、日志和性能框架。

### 分段计时

用 `perf_counter()` 测同一进程中分段耗时。报告 p50 和 p95，看典型帧和尾部情况。GPU 提交异步时应等结果可用再停表。本脚本的 `total_ms` 计到后处理结束，视频叠加、编码和落盘在计时区间外，真实部署的屏幕或控制延迟还应测完整链路。

### 定位资源瓶颈

Jetson 上可配合 `tegrastats` 记录温度、内存和各计算单元的负载。模型延迟下降后，解码或 CPU 图像处理可能变成主瓶颈。降低分辨率或采样密度后，要同时检查回归素材的感知输出。

## 代码示例

```python
from time import perf_counter

samples = [2.2, 3.1, 2.7]
start = perf_counter()
median = sorted(samples)[len(samples) // 2]
print(f'median={median} ms, calculation={(perf_counter()-start)*1000:.4f} ms')
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
python3 practice.py --video /path/to/road.mp4 --onnx /path/to/yolov8n.onnx
python3 practice.py --video /path/to/road.mp4 --engine ../lesson15/output/fp32.engine
python3 practice.py --video /path/to/road.mp4 --compare \
  ../lesson15/output/fp32.engine ../lesson15/output/fp16.engine
```

### 验收与动手修改

- 打开 `benchmark.json`、`frames.jsonl` 和 `preview.avi`。注明测试后端和素材类型，找到最高 p95 耗时的阶段。
- 用真实道路样本同时确认叠加车道线和车辆框。合成跑通只能验收流水线，实拍效果由你选的验证素材评价。

## 相关代码

- 分段计时、视频叠加、模型后端选择和精度对照。 [practice.py](practice.py)

## 外部资料摘要

- 官方将吞吐量、主机延迟和 GPU 计算时间分别报告，应用内测量应明确计时起点、终点和同步位置。 [TensorRT 性能测量](https://docs.nvidia.com/deeplearning/tensorrt/latest/performance/benchmarking.html)

下一课。 [Lesson 17](../lesson17/README.md)
