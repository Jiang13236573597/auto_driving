# Lesson 21 · 运动学自行车模型

写一个可重复运行的二维车辆。给定速度与前轮转角，计算下一步车辆位姿。

## 流程图

```mermaid
flowchart LR
    n0["当前后轴位姿"]
    n1["速度和前轮转角"]
    n2["求航向变化"]
    n3["积分 x 和 y"]
    n4["输出下一步位姿"]
    n0 --> n1 --> n2 --> n3 --> n4
```

当前后轴位姿 → 速度和前轮转角 → 求航向变化 → 积分 x 和 y → 输出下一步位姿。

## 知识点

### 为什么是自行车模型

把左右轮合并为前后两个虚拟轮，用后轴中心作坐标参考点。假设低速、平地、轮胎侧滑可以忽略。轴距 `L` 以米计，转角 `delta` 为前轮等效转角，和方向盘转角或舵机占空比通常不同。

### 连续状态方程

`x_dot = v*cos(yaw)`，`y_dot = v*sin(yaw)`，`yaw_dot = v*tan(delta)/L`。左转为正。恒定转角对应 `R=L/tan(delta)`，转角为零就是直线。轮距和整车占用需要在碰撞检查单独考虑。

### 离散积分与角度

先算一步航向变化，取当前与下一航向的中间值更新 x、y，再将角度归一到约 `[-π, π]`。时间步太粗时曲线会失真。初始状态、积分步骤和单位固定，才便于回归。

## 代码示例

```python
from math import atan
from vehicle import Pose, advance

initial = Pose()
for steering in (0.0, atan(0.32 / 1.6), -0.20):
    print(advance(initial, speed=1.0, steering=steering, wheelbase=0.32, dt=0.05))
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
```

### 验收与动手修改

- 打开 `trajectories.svg`，核对 1 m/s 的车直走 10 s 应接近 10 m，半径 1.6 m 匀转一圈回到起点。
- 把轴距改成 0.40 m 或把时间步增加，预测转弯半径及近似误差，画图验证。

## 相关代码

- 位姿、角度归一和积分。 [vehicle.py](vehicle.py)
- 生成 SVG 轨迹。 [plot_svg.py](plot_svg.py)
- 直行、圆形与 S 弯实验。 [practice.py](practice.py)

下一课。 [Lesson 22](../lesson22/README.md)
