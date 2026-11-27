# Lesson 23 · 扩展卡尔曼滤波融合轮速、IMU 和位置

用一个可直接观察状态与噪声的 EKF，把快速局部运动信息和低频绝对位置测量结合起来。

## 流程图

```mermaid
flowchart LR
    n0["上一步状态和协方差"]
    n1["轮速与陀螺预测"]
    n2["收到位置观测"]
    n3["用残差和增益修正"]
    n4["比较有无定位时的误差"]
    n0 --> n1 --> n2 --> n3 --> n4
```

上一步状态和协方差 → 轮速与陀螺预测 → 收到位置观测 → 用残差和增益修正 → 比较有无定位时的误差。

## 知识点

### 状态和不确定性

本课用状态 `[x,y,yaw,bias]`，`bias` 是陀螺零偏。轮速决定前进步长，角速度先减零偏再积分。协方差 P 描述状态的不确定性及相互耦合。拐弯时 x、y 对 yaw 的导数进入雅可比矩阵 F。

### 预测和更新

预测使用 `P_next = F P Fᵀ + Q`，Q 表示模型与输入噪声。位置观测到达时，残差 `z-Hx` 以及 `S=HPHᵀ+R` 决定修正。R 越大，滤波器越少依赖该测量。代码解线性方程得到增益，并用 Joseph 形式更新协方差。

### 失去观测怎么办

低频位置观测在 8 到 15 秒被关闭，轮速和陀螺还会继续预测。漂移会重新积累。重新收到带噪的观测后，估计收敛速度由 Q、R 和状态耦合决定。本例用于理解机制，实际还需统一坐标、校对测量时间和处理异常观测。

## 代码示例

```python
from practice import predict, update_position
import numpy as np

x, p = predict(np.zeros(4), np.eye(4)*0.1, speed=1.0, gyro=0.02, dt=0.1)
x, p = update_position(x, p, np.array([0.11, -0.01]))
print(x)
assert np.allclose(p, p.T)
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
```

### 验收与动手修改

- 打开 `position_error.svg`，标出 8–15 秒的断观测区间。比较纯里程计与融合误差的 RMS。
- 把位置噪声标准差从 0.07 提到 0.25，再分别改真实噪声和滤波参数。解释两者需要配合的原因。

## 相关代码

- 预测、位置修正、仿真 IMU 和误差曲线。 [practice.py](practice.py)

下一课。 [Lesson 24](../lesson24/README.md)
