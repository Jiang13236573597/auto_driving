# Lesson 05 · 霍夫变换与直道车道线

将稀疏边缘像素组合成左右车道线段，并明确报告单侧缺失。

## 流程图

```mermaid
flowchart LR
    n0["ROI 内的边缘"]
    n1["概率霍夫投票"]
    n2["按位置和斜率左右分组"]
    n3["拟合并绘制"]
    n4["记录缺失状态"]
    n0 --> n1 --> n2 --> n3 --> n4
```

ROI 内的边缘 → 概率霍夫投票 → 按位置和斜率左右分组 → 拟合并绘制 → 记录缺失状态。

## 知识点

### 直线的极坐标参数

直线可写为 `rho = x*cos(theta) + y*sin(theta)`，垂直线也有有限参数。边缘点对可能经过它的直线投票，局部峰值对应许多像素共同支持的直线。`HoughLinesP` 返回线段端点，便于检查长度和位置。

### 车道两侧的方向先验

前视画面中，左线通常从图底左边朝上方中心倾斜。使用 `x=m*y+b` 时，左线的 `dx/dy` 为负、右线为正。水平线几乎没有 y 跨度，先过滤以避免除零和地面横线污染。

### 合并与缺失处理

同侧多个线段可将端点联合拟合。画线时只外推到道路区域，观察稳定性。遮住一侧后该侧应报告缺失。阴影线、较急弯道和遮挡是这个直线模型的重点失败样本。

## 代码示例

```python
import cv2
import numpy as np

def candidate_segments(edges):
    segments = cv2.HoughLinesP(edges, 1, np.pi / 180, 28,
                               minLineLength=30, maxLineGap=18)
    return [] if segments is None else segments.reshape(-1, 4)
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
python3 practice.py --video ../lesson2/output/straight.avi
```

### 验收与动手修改

- 合成直道应报告左右均存在，遮挡样例应报告右线缺失。对照输出图检查叠加位置。
- 把 `minLineLength` 增到 90，比较遮挡边缘和断续白线。给曲线录像运行同一脚本并挑一帧解释偏差。

## 相关代码

- 线段筛选、两侧拟合和录像叠加。 [practice.py](practice.py)

## 外部资料摘要

- 标准霍夫变换输出直线参数，概率版本直接返回端点。距离与角度分辨率、阈值、最短线和允许缺口影响检出。 [OpenCV 霍夫变换](https://docs.opencv.org/4.x/d9/db0/tutorial_hough_lines.html)

下一课。 [Lesson 06](../lesson6/README.md)
