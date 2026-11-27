# Lesson 25 · 路径平滑、曲率限制与速度建议

把栅格折线变成候选参考线，并用障碍与转角限制判断能否交给控制器。

## 流程图

```mermaid
flowchart LR
    n0["读取 A* 栅格路径"]
    n1["只保留折点"]
    n2["平滑和等弧长采样"]
    n3["检查碰撞和曲率"]
    n4["记录候选速度"]
    n0 --> n1 --> n2 --> n3 --> n4
```

读取 A* 栅格路径 → 只保留折点 → 平滑和等弧长采样 → 检查碰撞和曲率 → 记录候选速度。

## 知识点

### 路径与轨迹

路径是一系列空间位置。轨迹还规定时间和速度。本课先把 A* 格点乘地图分辨率换为米，去掉直线段上冗余点。默认用 Chaikin 按 1/4 与 3/4 切角。也可以在每个折角前后各截取一段，用二次 Bézier 连接，折角本身作控制点，曲线两端沿原路径的方向切入和切出。最后按近似弧长采样。平滑点可能进入障碍，必须复查。

### 曲率与转角

用三个相邻样点的外接圆估计有符号曲率。连续极限下 `kappa=1/R`，自行车模型的转角为 `atan(L*kappa)`。接近尖角时曲率可能很大，转角超限意味着这条平滑线仍不可执行。

### 侧向加速度与速度

近似 `a_lat=v²*abs(kappa)`，因此给定横向加速度上限时，速度上界可用 `sqrt(a_lat_max/abs(kappa))`，直道再由全局限速限制。控制前还要将纵向加减速度、停车距离与速度连续性考虑进去。

## 代码示例

```python
from math import atan, sqrt

wheelbase, curvature, a_lat_max = 0.32, 1.5, 0.35
required_steering = atan(wheelbase * curvature)
curve_speed = min(0.60, sqrt(a_lat_max / abs(curvature)))
print(required_steering, curve_speed)
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
# 用不同的实际米制格点间距看转角条件的变化
python3 practice.py --round-corners --cell-size 3.0
```

### 验收与动手修改

- 查看 `path.svg` 和 `path.csv`，指出弯道哪几段候选速度降低。默认地图可能通过采样碰撞检查但因转角过大被拒绝。
- 观察不同格距的接受结果。改平滑次数、通道宽度或车辆轴距，找一条碰撞与转角两项都通过的候选。记录检查分辨率，细采样仍是近似。

## 相关代码

- 平滑、重采样、曲率、碰撞检查和 CSV。 [practice.py](practice.py)

下一课。 [Lesson 26](../lesson26/README.md)
