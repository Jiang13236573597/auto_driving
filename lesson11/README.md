# Lesson 11 · 补边、坐标还原、IoU 和 NMS

脱离框架，用手造数据验证常见的目标检测后处理，方便排查部署差异。

## 流程图

```mermaid
flowchart LR
    n0["保持比例缩放"]
    n1["记录缩放与补边"]
    n2["还原原图坐标"]
    n3["按 IoU 做分类别去重"]
    n0 --> n1 --> n2 --> n3
```

保持比例缩放 → 记录缩放与补边 → 还原原图坐标 → 按 IoU 做分类别去重。

## 知识点

### Letterbox

把长边缩放到目标尺寸，短边留空补边。原图 1200×600 变成 640×320 后，640×640 输入的顶部补边为 160，横向为 0。框还原先减补边，再分别除以实际横纵缩放比，最后裁剪至图像边界。

### 交并比

`IoU = 交集面积 / 并集面积`。两个边长 2 的方框水平错开 1 时，交集面积 2、并集面积 6，因此 `IoU = 1/3`。几何接口统一用连续的 `xyxy` 坐标，宽高由相减得到。

### 非极大值抑制

以分数从高到低扫描候选，已选同类框和新框重叠过高时抑制后者。阈值越小越容易合并邻近实例。不同类别分开抑制时，同一区域可保留不同类别。

## 代码示例

```python
from boxes import Detection, letterbox_geometry, restore_box, nms

geom = letterbox_geometry(1200, 600, 640)
restored = restore_box((64, 224, 320, 416), 1200, 600, geom)
boxes = [Detection(restored, 0.93, 2), Detection(restored, 0.62, 2)]
print(restored, nms(boxes))
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
```

### 验收与动手修改

- 还原结果应是 `(120,120,600,480)`，同类高重叠重复框被抑制。
- 构造标签不同但框相同的两个候选。再构造两个真实相邻目标，对比 NMS 阈值 0.25 和 0.60。

## 相关代码

- 后续各课复用的几何和 NMS。 [boxes.py](boxes.py)
- 手造框及断言。 [practice.py](practice.py)

下一课。 [Lesson 12](../lesson12/README.md)
