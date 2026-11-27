# Lesson 09 · 用小型 CNN 做第一次训练

从一项能看懂数据和标签的任务开始。训练一个二分类网络，区分连续竖线和亮度相近但杂乱的点。

## 流程图

```mermaid
flowchart LR
    n0["生成训练与验证样本"]
    n1["卷积和池化"]
    n2["计算交叉熵"]
    n3["反向传播和更新"]
    n4["独立样本验证"]
    n0 --> n1 --> n2 --> n3 --> n4
```

生成训练与验证样本 → 卷积和池化 → 计算交叉熵 → 反向传播和更新 → 独立样本验证。

## 知识点

### 张量与卷积

一批灰度图片使用 NCHW 形状。本课输入 `[N,1,24,24]`，二维卷积在每个位置复用同一小组权重，能提取相邻像素形成的结构。池化降低分辨率，连续两次减半后空间尺寸为 6×6。最后一层输出两个 logits。

### 损失、训练和推理

交叉熵将 logits 和整数类别一起使用，已包含内部对数归一化步骤。训练按清梯度、前向、反传、更新顺序进行。验证要切换到 `eval()` 和 `inference_mode()`，参数保持固定。

### 数据拆分和过拟合

两套数据用不同随机种子。否则模型可能利用重复像素模式，验证分数会过高。两类尽量给相近的亮像素数量，迫使网络利用几何。模型在这种合成任务上的准确率只衡量这项小实验。

## 代码示例

```python
import torch
from torch import nn

net = nn.Conv2d(1, 8, 5, padding=2)
batch = torch.zeros(4, 1, 24, 24)
features = net(batch)
assert features.shape == (4, 8, 24, 24)
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

用已安装 PyTorch 的 Python 环境运行。若走 CPU，通过设备对应的 PyTorch 安装方式取得匹配的 Python 构建，再验证 `import torch`。

```bash
python3 -c 'import torch; print(torch.__version__)'
python3 practice.py --epochs 8
```

### 验收与动手修改

- 打开 `learning.svg` 和 `learning.csv`，写下训练、验证损失的走势及验证准确率。验证集若不进步，先检查数据和学习率。
- 把 `lr` 放大十倍或删一层卷积，保存两轮结果。在记录中区分训练损失和验证准确率。

## 相关代码

- 小型 CNN、独立验证集与训练曲线。 [practice.py](practice.py)

## 外部资料摘要

- 官方入门分为数据加载、定义模型、训练与测试循环、保存权重。`state_dict` 存参数，加载时还需知道模型结构。 [PyTorch Quickstart](https://docs.pytorch.org/tutorials/beginner/basics/quickstart_tutorial.html)
- NVIDIA 安装指南强调 Python 构建和 JetPack 的对应关系。使用 CUDA 时，先确认自己的 JetPack 有受支持的轮子或容器，再验证 `torch.cuda.is_available()`。本课的 CNN 可以用 CPU。 [Jetson 上的 PyTorch](https://docs.nvidia.com/deeplearning/frameworks/install-pytorch-jetson-platform/index.html)

下一课。 [Lesson 10](../lesson10/README.md)
