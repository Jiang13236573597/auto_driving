# Lesson 08 · 时序滤波、置信状态与感知回归

让感知输出能区分新鲜证据、短时保留与持续缺失，为后面的停车条件保留可靠的时间信息。

## 流程图

```mermaid
flowchart LR
    n0["单帧偏差与采集时间"]
    n1["异常跳变检查"]
    n2["指数平滑"]
    n3["新鲜、保留或缺失"]
    n4["记录并验证状态"]
    n0 --> n1 --> n2 --> n3 --> n4
```

单帧偏差与采集时间 → 异常跳变检查 → 指数平滑 → 新鲜、保留或缺失 → 记录并验证状态。

## 知识点

### 指数移动平均

`filtered = alpha*current + (1-alpha)*previous`。较小的 alpha 能抑制抖动，同时增大响应滞后。固定 alpha 主要适合采样周期相近的序列，变帧率时可以按 `1-exp(-dt/tau)` 计算权重。

### 异常和证据时间

如果新候选与旧结果差得太大，短期把它当离群点。轻微遮挡可以保留上一条证据，但 `held` 输出携带上一条有效观测的时间，不能把当前帧时间写成新证据。超过 `hold_s` 后需允许在合理的新位置重新捕获。

### 回归需要失败样本

固定输入片段、参数和输出规则。直道看误抖动，曲线看跟随延迟，遮挡验证从 `fresh` 到 `held` 再到 `missing`。下游对 `held` 如何处理应由系统要求决定，并能在日志中追溯。

## 代码示例

```python
from lane_filter import LaneFilter

filter_ = LaneFilter(alpha=0.35, hold_s=0.25)
for time_s, measurement in [(0, 4), (0.1, None), (0.4, None), (0.5, 8)]:
    print(filter_.update(time_s, measurement))
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
```

### 验收与动手修改

- 在 `lane_replay.csv` 找到右线从遮挡到超时的片段，核对 `evidence_s` 在保留阶段没有前移。
- 把保留时间从 0.25 秒改成 0.1 秒，再把 alpha 改成 0.15。比较缺失报告时刻和转弯响应。

## 相关代码

- 时序状态、边界条件与滤波。 [lane_filter.py](lane_filter.py)
- 生成并回归三种固定场景。 [practice.py](practice.py)

下一课。 [Lesson 09](../lesson9/README.md)
