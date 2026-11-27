# Lesson 07 · 弯道边界拟合与车道中心线

拟合带弯曲的左右边界，并输出带符号的车道偏差。

## 流程图

```mermaid
flowchart LR
    n0["鸟瞰二值图"]
    n1["底部直方图找起点"]
    n2["滑窗搜集边界像素"]
    n3["拟合两条曲线"]
    n4["检查宽度并取中线"]
    n0 --> n1 --> n2 --> n3 --> n4
```

鸟瞰二值图 → 底部直方图找起点 → 滑窗搜集边界像素 → 拟合两条曲线 → 检查宽度并取中线。

## 知识点

### 滑动窗口如何跟随曲线

统计图像下半部每列的命中数，左右各取一个峰作初始位置。窗口从近处向远处走，有足够像素时更新中心。窗口太小会跟丢急弯，太大会混进阴影与其他线。

### 选 x=f(y) 的原因

对每个图像行，车道边界预期有一个横坐标，适合以 `x = a*y² + b*y + c` 拟合。把 `y` 除以图高后再求系数可改善数值量级。两侧要在同一批 y 上取值，中心为 `(x_left+x_right)/2`。

### 几何校验与偏差符号

宽度异常或两线交叉时将结果标成缺失。代码示例输出 `vehicle_x - lane_center_x`，图像向右为正。ROS 的车体坐标向左为正，转换时要明确这两套定义。默认输出单位是鸟瞰像素。

## 代码示例

```python
import numpy as np

y = np.array([0.1, 0.3, 0.6, 0.9])
left = np.array([120, 110, 99, 97])
right = left + 260
curve = np.polyfit(y, (left + right) / 2, deg=2)
print(np.polyval(curve, 0.9))
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
python3 practice.py --image ../lesson2/output/curve/frame_000.png
```

### 验收与动手修改

- 比较直道与弯道的绿色中线。遮住右线后应输出 `None`，不要用 0 表示缺失。
- 把滑窗宽度减半，再给曲线添加更大弯度。记录最先消失的是近处还是远处窗口，解释原因。

## 相关代码

- 通用二值鸟瞰直方图、滑窗和拟合。 [lane_fit.py](lane_fit.py)
- 从前视图得到拟合和偏差。 [lane_pipeline.py](lane_pipeline.py)
- 直道、弯道与遮挡练习。 [practice.py](practice.py)

下一课。 [Lesson 08](../lesson8/README.md)
