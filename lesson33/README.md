# Lesson 33 · 相机标定与地面坐标验证

用棋盘格解决镜头几何，再用地面实测点把像素转成车体系下的前向距离和左向距离。没有硬件时先跑解析投影自检。

## 流程图

```mermaid
flowchart LR
    n0["棋盘格多视角图片"]
    n1["估计内参和畸变"]
    n2["测量地面对应点"]
    n3["求像素到地面转换"]
    n4["用留出点量化误差"]
    n0 --> n1 --> n2 --> n3 --> n4
```

棋盘格多视角图片 → 估计内参和畸变 → 测量地面对应点 → 求像素到地面转换 → 用留出点量化误差。

## 知识点

### 内参实验

棋盘格指内部角点数量，格边长以米计。相机曝光与分辨率固定，从不同距离、位置和倾角拍摄，覆盖边角。角点定位后用 `calibrateCamera` 解内参和畸变，查看总体和各视图重投影 RMS，查找模糊、反光和重复视角。

### 地面映射实验

固定相机在车上的高度和俯仰。以约定的后轴参考点量若干地面标记的 `(forward,left)`，记录原始图像像素 `(u,v)`。用内参把像素去畸变后，再拟合到米制地面。四对点是最少条件，测量点要分散，两组验证点与拟合点独立。

### 适用范围和误差来源

标定用于同一分辨率、焦距、安装姿态和平面。宽广范围都测试地面误差，重点记录控制前视区间。重投影误差小只能说明内参模型对角点拟合得好，不能替代地面米制验证。车身俯仰、上坡和图像下采样都可能影响映射。

## 代码示例

```python
import numpy as np
from calibration import fit_ground, project

uv = np.float64([[90,180], [230,180], [190,95], [130,95]])
xy = np.float64([[0.4,0.3], [0.4,-0.3], [1.5,-0.3], [1.5,0.3]])
H = fit_ground(uv, xy)
print(project(H, [[160, 140]]))
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

地面点 CSV 表头为 `u_px,v_px,forward_m,left_m`。用实际棋盘内角点数和格边长代入命令。文件分别保存拟合点与验证点。

```bash
python3 practice.py
python3 practice.py intrinsics 'calibration_images/*.png' --corners 9 6 --square-m 0.025
python3 practice.py ground --intrinsics output/intrinsics.npz \
  --fit ground_fit.csv --validate ground_check.csv
```

### 验收与动手修改

- 纯合成验证点误差应接近零。真实实验记录不同距离上的厘米误差，并解释远处的误差为何通常变大。
- 将棋盘内角点数量输错，观察成功帧数。调整地面拟合点的分布后跑相同验证点，比较效果。
- 保留 `calibration.npz` 给 Lesson 37，可连同原始照片、拟合与验证数据记录对应分辨率。

## 相关代码

- 棋盘格求解、校正坐标与平面映射。 [calibration.py](calibration.py)
- 标定入口和合成留出点自检。 [practice.py](practice.py)

## 外部资料摘要

- 用已知 3D 角点和图像 2D 角点求相机参数，随后用投影误差评估。`undistortPoints` 可将观测坐标转换到指定校正像平面。 [OpenCV 相机标定](https://docs.opencv.org/4.x/dc/dbb/tutorial_py_calibration.html)

下一课。 [Lesson 34](../lesson34/README.md)
