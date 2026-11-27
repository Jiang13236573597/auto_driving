# Lesson 34 · 底盘接口、独立看门狗与台架

先用纯 Python 建立执行器侧的最小状态机。取得底盘后，在架空车轮条件下验证发送命令和失效保护。

## 流程图

```mermaid
flowchart LR
    n0["接收上层驱动命令"]
    n1["底盘检查使能和范围"]
    n2["更新执行输出"]
    n3["本地时钟检查超时"]
    n4["人工复位"]
    n0 --> n1 --> n2 --> n3 --> n4
```

接收上层驱动命令 → 底盘检查使能和范围 → 更新执行输出 → 本地时钟检查超时 → 人工复位。

## 知识点

### 上下层职责

Jetson 计算目标速度和前轮角，底盘控制器处理编码器、执行器、电源和本地超时。台架先校验方向和机械行程。阿克曼底盘接收车速与等效前轮角，差速底盘可用 `v_left=v-omega*b/2`、`v_right=v+omega*b/2` 换算，b 为两驱动轮间距。

### 独立看门狗

底层用自身单调时钟检查有效包是否及时到达。上电保持停止，未人工使能时忽略运行命令。运行状态收到超速、无效值或过期命令时取消使能。超时后即使消息恢复，仍要重新人工使能。物理急停需独立于 Jetson 进程与串口。

### 课程串口约定

Lesson 37 的可选连接使用 115200、8N1 的 ASCII 行。`ARM` 后控制器成功时回复 `ACK ARM`，`CMD <speed_m_s> <angle_rad>` 只在已使能且范围有效时接受，`STOP` 立即停止并解除使能。底盘只在每个完整合法命令到达时刷新看门狗。可按实际底盘协议重写适配层。

## 代码示例

```python
from bench import Watchdog, Drive

controller = Watchdog(ttl=0.20)
assert controller.arm()
assert controller.receive(0.02, Drive(0.10, 0.15))
print(controller.tick(0.15), controller.tick(0.35))
assert not controller.armed
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

```bash
python3 practice.py
cc -std=c11 -Wall -Wextra watchdog.c -o /tmp/course_watchdog
/tmp/course_watchdog
```

### 验收与动手修改

- 软件样例检查上电停止、超时停止、急停和边界。把 `ttl` 改为 0.1 秒，添加两个相邻的边界用例。
- C 练习验证无符号系统计时回绕时的时间差计算，再加一个超范围命令用例。底层主循环要持续调用 `tick`，即使串口暂时没有消息。
- 取得底盘后架空车轮，先试短时间、小速度和小角度。拔掉上层通信并测超时后的实际输出，手动急停后再检查恢复条件。
- 将 `bench.py` 的状态机映射到实际控制器 API 或固件。确认急停、驱动禁能、失联超时由真实底盘独立执行后，再进入实车练习。

## 相关代码

- 执行器侧状态机教学参考。 [bench.py](bench.py)
- C11 版看门狗、无符号计时与急停状态。 [watchdog.c](watchdog.c)
- 架空台架前可运行的断言。 [practice.py](practice.py)

下一课。 [Lesson 35](../lesson35/README.md)
