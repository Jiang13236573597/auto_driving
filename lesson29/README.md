# Lesson 29 · 用几何模型渲染虚拟车载相机

把运动学世界里的小车位姿变成真正变化的前视画面。让后续感知从像素重新估计道路。

## 流程图

```mermaid
flowchart LR
    n0["预计算像素射线"]
    n1["和地面求交"]
    n2["按车辆位姿转到世界系"]
    n3["给车道边界着色"]
    n4["从画面反算中心线"]
    n0 --> n1 --> n2 --> n3 --> n4
```

预计算像素射线 → 和地面求交 → 按车辆位姿转到世界系 → 给车道边界着色 → 从画面反算中心线。

## 知识点

### 渲染是从像素找地面

本课虚拟相机水平面向正前。对地平线 `cy` 以下像素，在平面地面上有 `forward=f*h/(row-cy)`，`left=(cx-col)*forward/f`。每个像素根据所在的世界地面点决定是否在道路标线内。向量化不同像素可以一次生成整幅图。

### 世界坐标和车体坐标

画面投影先考虑相机距后轴的偏移，再按车辆 yaw 旋转、平移到世界。对同一条世界中心线，车横向左移时，两条线在车的视角相对向右，提取出的中心左坐标变为负。

### 从图像读回车道

按前向距离选择多行，从白边和黄边的中位列位置反算各自的横向坐标。只有两条边都存在，宽度合理且多个距离有观测时，才返回按近到远排序的车体路径。这里用理想针孔、平地和明确颜色。

## 代码示例

```python
from sim_camera import render, image_to_path

# Pose 来自 lesson21/vehicle.py，practice.py 含导入设置。
from practice import Pose
for lateral in (0.0, 0.15):
    image = render(Pose(1.3, lateral, 0), straight=True)
    print(image_to_path(image)[0])
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
```

### 验收与动手修改

- 比较 `center.png`、`left.png` 和 `turned.png`。左移 0.15 m 后，第一个中线样点的 left 应小于 -0.10 m。
- 改相机高度、视场或 yaw，观察可用点数。查看遮挡模式为何会返回空列表。

## 相关代码

- 几何渲染、颜色提取与路径反投影。 [sim_camera.py](sim_camera.py)
- 居中、偏移、车辆偏航和遮挡。 [practice.py](practice.py)

下一课。 [Lesson 30](../lesson30/README.md)
