# Lesson 06 · 相机模型、透视与鸟瞰图

从图像射线理解地面投影，并用第五个已知点测量平面几何误差。

## 流程图

```mermaid
flowchart LR
    n0["图像像素"]
    n1["按内参去畸变"]
    n2["四个地面对应点"]
    n3["求平面单应矩阵"]
    n4["投影并验证留出点"]
    n0 --> n1 --> n2 --> n3 --> n4
```

图像像素 → 按内参去畸变 → 四个地面对应点 → 求平面单应矩阵 → 投影并验证留出点。

## 知识点

### 内参与外参

针孔模型下，`u = fx*X/Z + cx`、`v = fy*Y/Z + cy`，`Z` 是相机光轴前方深度。内参描述焦距与主点，外参描述坐标系间旋转和平移。径向畸变常在画面边缘造成直线弯曲，切向畸变与镜头和成像平面装配偏差有关。

### 单应矩阵的适用范围

单应矩阵是 3×3 的平面投影关系，乘齐次坐标后还要除以第三分量。至少四对不共线点可确定映射。地面轮廓适合应用这类映射，车辆顶部和立体结构会被错误地投到地面。靠近地平线时坐标对像素噪声更敏感。

### 鸟瞰像素与米

输出矩形若只人为设宽高，只能得到鸟瞰像素。目标点对应真实地面测量坐标时，平面映射才具备米制含义。拟合使用四个点，再用其他点检验是否配对、单位和方向正确。

## 代码示例

```python
import cv2
import numpy as np

pixels = np.float32([[88, 190], [232, 190], [185, 130], [135, 130]])
rectangle = np.float32([[0, 199], [159, 199], [159, 0], [0, 0]])
H = cv2.getPerspectiveTransform(pixels, rectangle)
point = cv2.perspectiveTransform(np.float32([[[160, 160]]]), H)[0, 0]
print(point)
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
python3 practice.py --distorted /path/to/frame.png --calibration /path/to/intrinsics.npz
```

### 验收与动手修改

- 打开 `output/bird.png`，说明远处车道变宽的原因。默认投影的第五点误差应接近零，这是已知数学模型的自检。
- 调换四点中的两个点或移动一个点，查看图像和留出点误差。已校正录像使用对应的校正几何，避免重复去畸变。

## 相关代码

- 鸟瞰变换、已知点验证和可选去畸变。 [practice.py](practice.py)

## 外部资料摘要

- 标定用多视角标定板估计焦距、主点与畸变系数，之后可重映射图像。重投影误差用来检查检测和模型是否一致。 [OpenCV 相机标定](https://docs.opencv.org/4.x/dc/dbb/tutorial_py_calibration.html)
- `getPerspectiveTransform` 从四对点求透视变换，`warpPerspective` 用于整图重采样，单独转换坐标可用 `perspectiveTransform`。 [OpenCV 几何变换](https://docs.opencv.org/4.x/da/d6e/tutorial_py_geometric_transformations.html)

下一课。 [Lesson 07](../lesson7/README.md)
