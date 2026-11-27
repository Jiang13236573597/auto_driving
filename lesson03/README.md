# Lesson 03 · 像素坐标、裁剪和缩放

用 NumPy 操作图像并追踪坐标变换。给缩略图的一个像素找到在裁剪前原图中的对应位置。

## 流程图

```mermaid
flowchart LR
    n0["读取 BGR 图像"]
    n1["切出道路区域"]
    n2["缩小区域"]
    n3["把标记点映回原图"]
    n0 --> n1 --> n2 --> n3
```

读取 BGR 图像 → 切出道路区域 → 缩小区域 → 把标记点映回原图。

## 知识点

### 坐标与内存

几何坐标写 `(x,y)`，数组访问写 `image[y,x]`。左上角为原点，往右和往下增加。切片通常与原数组共享内存，调试绘制时用 `copy()` 保留输入图。

### 灰度与数据类型

灰度转换将三通道合为单通道，亮度权重随颜色转换定义变化。`uint8` 适合存像素，对图像做差时先转有符号整数或浮点，避免 0 减 1 回绕到 255。

### 两次坐标变换

裁剪移除了 `(x0,y0)` 的原图偏移。缩小后使用实际输出宽高计算比例，奇数尺寸四舍五入会让横纵比例略有差异。用像素中心约定时，横坐标还原为 `x0 + (u + 0.5) * crop_w / resized_w - 0.5`，纵坐标同理。

## 代码示例

```python
import numpy as np
import cv2

image = np.zeros((80, 160, 3), np.uint8)
roi = image[20:, 40:120]
small = cv2.resize(roi, (40, 30), interpolation=cv2.INTER_AREA)
u, v = 10, 5
x = 40 + (u + 0.5) * roi.shape[1] / small.shape[1] - 0.5
y = 20 + (v + 0.5) * roi.shape[0] / small.shape[0] - 0.5
print(x, y)  # (60.5, 30.5)
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
python3 practice.py --image ../lesson2/output/frame_000.png
```

### 验收与动手修改

- 找到 `mapping.png` 和 `small.png` 的红点。放大对照时应位于同一个道路物理位置。
- 交换 `x` 和 `y` 试错，再改为 0.37 倍缩放，检查使用实际输出尺寸后仍可还原。

## 相关代码

- 裁剪、缩放、灰度和原图回标。 [practice.py](practice.py)

## 外部资料摘要

- OpenCV 区分缩放、仿射和透视变换。缩小通常可用区域插值，分类掩膜应使用最近邻，避免插值引入不存在的类别。 [OpenCV 几何变换](https://docs.opencv.org/4.x/da/d6e/tutorial_py_geometric_transformations.html)

下一课。 [Lesson 04](../lesson4/README.md)
