# Lesson 12 · 测量误检、漏检与阈值取舍

建立一小批带人工标注的验证帧。按检测阈值生成混淆统计并定位具体错误。

## 流程图

```mermaid
flowchart LR
    n0["抽样并人工标注"]
    n1["按分数筛选"]
    n2["同类框按 IoU 一对一匹配"]
    n3["计算精确率和召回率"]
    n4["保留错误样本"]
    n0 --> n1 --> n2 --> n3 --> n4
```

抽样并人工标注 → 按分数筛选 → 同类框按 IoU 一对一匹配 → 计算精确率和召回率 → 保留错误样本。

## 知识点

### 匹配与统计口径

预测按分数排序，匹配同类并且 IoU 达标的尚未使用真值框。匹配算 TP，多余或错类的预测算 FP，未匹配真值算 FN。每个真值最多配一次，重复预测自然产生 FP。

### 精确率、召回率和抽样

精确率 `TP/(TP+FP)` 回答“报出的框有多少正确”，召回率 `TP/(TP+FN)` 回答“目标有多少被找到”。分母为零的指标写为空。保留无目标的负样本帧才能测到空旷场景误报。

### 小样本诊断

本课用几个阈值看变化。不要只从连续视频抽大量相似帧，可按白天、阴影、遮挡分段抽样。完整 AP 需要更系统地扫分数阈值并评价 PR 曲线。

## 代码示例

```python
from practice import demo, evaluate

truth, predictions = demo()
for confidence in (0.25, 0.60):
    metrics, errors = evaluate(truth, predictions, confidence, match_iou=0.5)
    print(metrics, [(item['frame'], item['kind']) for item in errors])
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

先运行内置样例。真实标注 `labels.jsonl` 每行形如 `{"frame":5,"boxes":[{"xyxy":[20,40,100,160],"class_id":2}]}`，确认过的负样本写 `"boxes":[]`。

```bash
python3 practice.py
python3 practice.py --truth labels.jsonl --predictions ../lesson10/output/detections.jsonl
```

### 验收与动手修改

- 合成样例在阈值 0.25 时应有 TP=2、FP=1、FN=0；阈值 0.60 时为 TP=1、FP=0、FN=1。
- 在真实录像保存每种错误的代表帧，记录原因是分数不足、类别不对，还是框位置偏差导致 IoU 未达标。

## 相关代码

- 阈值、匹配、指标和逐帧错误列表。 [practice.py](practice.py)

下一课。 [Lesson 13](../lesson13/README.md)
