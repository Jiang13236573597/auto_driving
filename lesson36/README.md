# Lesson 36 · 故障停车、影子运行和重新使能

在车轮悬空前先写好上层互锁。用真实画面时可只计算和记录命令，再用台架确认停机链路。

## 流程图

```mermaid
flowchart LR
    n0["输入相机、车道和通信状态"]
    n1["判断证据时间和急停"]
    n2["允许计算运行命令或解除使能"]
    n3["输出速度及原因"]
    n4["等待人工恢复"]
    n0 --> n1 --> n2 --> n3
    n3 -->|下一批输入| n0
    n2 -->|解除使能| n4
    n4 -->|人工使能并重新检查| n1
```

输入相机、车道和通信状态 → 判断证据时间和急停 → 允许计算运行命令或解除使能 → 输出速度及原因 → 等待人工恢复。

## 知识点

### 影子运行

正常执行感知、前视点选择和转向计算，暂时只写日志。检查车体左侧目标产生正转角，偏移或遮挡时的命令符合预期。在台架运行前核对相机、车道宽度、单位和超时设置。

### 软件互锁与锁存

急停、链路异常、相机证据过期或丢线会解除上层使能。输入恢复后，根据 `waiting_enable` 继续保持零速。与 Lesson 31 仿真的自动回归不同，实体练习要求人工重新使能。

### 两道独立检查

上层按采集新鲜度和几何有效性控制发出的命令；底盘单独检查接收时间与实体急停。上层进程被冻结时无法主动发 STOP，此时由底盘看门狗停车。端到端确认要测实际停止时间和距离。

## 代码示例

```python
from interlock import Interlock

gate = Interlock(max_age=0.20)
print(gate.step(1.0, 1.0, True, True, enable=True))
print(gate.step(1.1, 1.1, False, True))
print(gate.step(1.2, 1.2, True, True))
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
# 有相机和标定文件后，只计算命令并写日志
python3 ../lesson37/practice.py --device 0 --calibration ../lesson33/output/calibration.npz
```

### 验收与动手修改

- `interlock.csv` 要包含 `lane_missing`、`capture_stale`、`link_lost` 和 `emergency`。清除故障后仍应等人工使能。
- 台架逐个测试遮住线、停相机、断开串口和急停。记录触发条件与实际停止，并在恢复输入后检查无自动运动。

## 相关代码

- 上层互锁与锁存。 [interlock.py](interlock.py)
- 表驱动故障重放并记录。 [practice.py](practice.py)

下一课。 [Lesson 37](../lesson37/README.md)
