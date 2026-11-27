# Lesson 04 · 颜色掩膜、边缘与道路区域

构建车道线候选像素。通过观察颜色、边缘和道路区域三张图，判断阈值在阴影和亮光下的差异。

## 流程图

```mermaid
flowchart LR
    n0["输入图像"]
    n1["HSV 与灰度分支"]
    n2["颜色掩膜与 Canny"]
    n3["道路区域筛选"]
    n4["保存中间图"]
    n0 --> n1 --> n2 --> n3 --> n4
```

输入图像 → HSV 与灰度分支 → 颜色掩膜与 Canny → 道路区域筛选 → 保存中间图。

## 知识点

### HSV 阈值

色调 H 表示颜色，饱和度 S 表示纯度，明度 V 表示亮度。OpenCV 的 8 位 HSV 中 H 为 0–179，S、V 为 0–255。白线通常低饱和、高亮度，黄线通常处于一段 H 范围且饱和度较高。掩膜是每像素 0 或 255。

### Canny 的四步

先通过 GaussianBlur 压制噪声，再用局部梯度检测亮度变化。非极大值抑制将粗边缘细化，双阈值和连通性保留可信或与强边缘相连的弱边缘。车道标记常有两条边，护栏、接缝也会产生强边缘。

### 道路区域与误差

固定梯形 ROI 可以排除天空等无关区域。摄像头高度、俯仰角、道路坡度或弯道都会改变车道位置。先检查 ROI 是否盖住目标，再调颜色或边缘阈值。

## 代码示例

```python
import cv2
from vision import color_mask, road_region
from pathlib import Path

image = cv2.imread(str(Path('../lesson2/output/frame_000.png')))
mask = color_mask(image)
roi = road_region(*mask.shape)
combined = cv2.bitwise_and(mask, roi)
print(cv2.countNonZero(combined))
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
python3 practice.py --image ../lesson2/output/frame_000.png
```

### 验收与动手修改

- 对照 `straight_colors.png` 与 `shadow_colors.png`，指出阴影在哪一段影响白色像素。查看 `crop_edges` 是否仍保留了相同路段的部分边缘。
- 将白线 V 下限分别设为 130 和 210，数一数掩膜像素。在自己的录像中找一处墙反光或护栏，看看是否有相同颜色响应。

## 相关代码

- HSV 与 ROI 函数。 [vision.py](vision.py)
- 导出中间结果图。 [practice.py](practice.py)

## 外部资料摘要

- Canny 结合降噪、梯度、非极大值抑制和滞后阈值。较低阈值保留与强边缘连通的弱候选，调参应同时观察抖动、断边和背景噪声。 [OpenCV Canny](https://docs.opencv.org/4.x/da/d22/tutorial_py_canny.html)

下一课。 [Lesson 05](../lesson5/README.md)
