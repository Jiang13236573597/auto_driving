# Lesson 38 · 整理证据并验收低速小车

把软件日志、实车录像、标定和底盘测试整理成一套可重复执行的验收实验，明确每个结论由哪份证据支持。

## 流程图

```mermaid
flowchart LR
    n0["保存环境和标定"]
    n1["按场景采集日志与视频"]
    n2["检查指令和车辆实际反应"]
    n3["填表并关联证据"]
    n4["留出可重复测试记录"]
    n0 --> n1 --> n2 --> n3 --> n4
```

保存环境和标定 → 按场景采集日志与视频 → 检查指令和车辆实际反应 → 填表并关联证据 → 留出可重复测试记录。

## 知识点

### 软件证据和物理证据

日志可验证丢线后应用发送的速度为零、转角为零，并说明程序为何停车。车体是否实际停住、用了多长时间、有没有离开车道，需要场外视频或实测。急停或通信中止时日志可能中断，底盘侧观测和外部记录尤其重要。

### 验收条件如何写

在测试前记录最大速度、轨道宽、车辆宽、台架超时值、标定版本和运行参数。检查直线、缓弯和丢线停车，再测台架断通信和实体急停。 每个场景记录预期、实际值和证据位置，测试失败后留下对应日志。

### 可追溯的项目交付

保留课程代码、真实相机校准文件、关键参数、日志和一段短视频。直道与弯道用不同日志。演示可先做 `mock` 版检查报告结构，物理验收另填人工记录。

## 代码示例

```python
from pathlib import Path
from practice import read_log, inspect

log = read_log(Path('../lesson37/output/drive.csv'))
print(inspect(log, 'lost_lane'))
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
# 先在 lesson37 目录运行 python3 practice.py，再回到 lesson38
python3 practice.py
# 或指定另外保存的模拟日志
python3 practice.py --mock-log /path/to/mock_drive.csv
# 完成现场实验后检查各次运行的记录
python3 practice.py --straight evidence/straight.csv \
  --curve evidence/curve.csv --lost-lane evidence/lost_lane.csv
```

### 验收与动手修改

- `output/report.json` 中每条 `command_check` 要与其真实场景对应。默认只验证 Lesson 37 的模拟丢线运行，报告保留 `mock` 标签。
- 用 `验收记录模板.md` 补齐车身状态、场地、急停和台架通信超时证据。重复一次，写下重复测试中最大的横向偏差与停车距离。
- 向另一位读者展示一条证据链：原始图像出现问题、感知状态变化、软件指令减为零、底盘实际停止。

## 相关代码

- 检查命令日志、区分软件与现场验收。 [practice.py](practice.py)
- 实体测试记录表。 [验收记录模板.md](验收记录模板.md)
