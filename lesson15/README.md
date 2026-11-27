# Lesson 15 · TensorRT 引擎构建、精度和基准

在目标 Jetson 上编译并测量 TensorRT 引擎。理解构建、执行、精度与平台之间的关系。

## 流程图

```mermaid
flowchart LR
    n0["核对 JetPack 与 TensorRT"]
    n1["ONNX 编译生成引擎"]
    n2["预热和计时"]
    n3["比较精度和速度"]
    n4["在同一 Jetson 保存日志"]
    n0 --> n1 --> n2 --> n3 --> n4
```

核对 JetPack 与 TensorRT → ONNX 编译生成引擎 → 预热和计时 → 比较精度和速度 → 在同一 Jetson 保存日志。

## 知识点

### 引擎和张量

TensorRT 解析图后选择硬件执行策略，生成引擎。引擎与构建环境密切相关，课程在目标 Jetson 上构建。`engine.py` 用 TensorRT 的命名张量 API 分配固定形状的 CUDA 缓冲区，提交当前 CUDA 流，读回输出时同步。只加载本课程从自己模型构建的引擎。

### 版本与精度路线

`trtexec --help` 用于确认本机选项。TensorRT 10 的 `--fp16` 允许构建器选择 FP16 运算。TensorRT 11 从模型图读取显式类型，已经移除 `--fp16`，用 ModelOpt AutoCast 等工具先得到验证过的混合精度 ONNX。本课 FP32 命令禁用 TF32 作为对照。

### 吞吐量与延迟

先预热，避免把加载、编译和第一次缓存成本计入稳态。延迟反映一份输入多久得到输出，吞吐量是单位时间完成的数量。`trtexec` 的 GPU 时间和主机端统计不含本应用视频解码、车道线和叠加，Lesson 16 再测系统路径。

## 代码示例

```bash
trtexec --onnx=yolov8n.onnx --saveEngine=yolov8n_fp32.engine \
  --noTF32 --warmUp=500 --duration=3
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
# 先核对生成命令，不需要 TensorRT 或模型
python3 practice.py --major 10 --onnx /path/to/yolov8n.onnx --print-only
# Jetson TensorRT 10
python3 practice.py --major 10 --onnx /path/to/yolov8n.onnx
# Jetson TensorRT 11，分别提供正常与显式混合精度的图
python3 -m modelopt.onnx.autocast --onnx_path /path/to/yolov8n.onnx \
  --output_path /path/to/yolov8n_mixed.onnx
python3 practice.py --major 11 --onnx /path/to/yolov8n.onnx \
  --fp16-onnx /path/to/yolov8n_mixed.onnx
```

### 验收与动手修改

- 在 `output/fp32.log` 和 `output/fp16.log` 找延迟中位数和吞吐量，记录输入尺寸和板上电源模式。11.x 尚未准备混合精度模型时可独立完成 FP32 构建。
- 构建完两个引擎后在 Lesson 16 用 `--compare` 对同一帧验证检测输出，再讨论速度是否值得。

## 相关代码

- 按 10.x 或 11.x 选择构建命令并保存日志。 [practice.py](practice.py)
- 固定 I/O 的 TensorRT 执行接口。 [engine.py](engine.py)

## 外部资料摘要

- `trtexec` 可以从 ONNX 构建或从已有引擎加载，提供 warm-up、duration、分位数和不同传输口径等基准选项。 [NVIDIA TensorRT 性能测量](https://docs.nvidia.com/deeplearning/tensorrt/latest/performance/benchmarking.html)
- 11.x 移除了若干构建器精度选项。FP16/BF16 混合精度要在模型转换阶段定义，支持的标志以所装版本为准。 [迁移到 TensorRT 11 的 trtexec](https://docs.nvidia.com/deeplearning/tensorrt/latest/api/migration/tensorrt-10x-to-11x-trtexec.html)
- AutoCast 可在支持的 ModelOpt 环境中读取 FP32 图并输出混合精度图。若工具环境与 Jetson 不同，在支持的机器上生成 ONNX，再到 Jetson 构建和验证引擎。 [NVIDIA Model Optimizer AutoCast](https://nvidia.github.io/Model-Optimizer/guides/8_autocast.html)

下一课。 [Lesson 16](../lesson16/README.md)
