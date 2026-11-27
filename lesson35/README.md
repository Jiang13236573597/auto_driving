# Lesson 35 · 编码器回绕与执行器标定

用 C 验证底层计数回绕，再用 Python 从命令与实测速度估计驱动的死区和响应。

## 流程图

```mermaid
flowchart LR
    n0["采集命令和反馈"]
    n1["处理计数回绕并换算轮速"]
    n2["估计死区和增益"]
    n3["检查误差与方向"]
    n0 --> n1 --> n2 --> n3
```

采集命令和反馈 → 处理计数回绕并换算轮速 → 估计死区和增益 → 检查误差与方向。

## 知识点

### 计数器回绕

16 位无符号计数器的范围是 0–65535。先按模 65536 求增量，再映射到有符号的最短方向。前提是两次采样之间的实际脉冲数绝对值小于 32768。采样率与最大轮速一起决定该条件。

### 命令、死区和速度响应

小油门可能无法克服静摩擦。在线性运动区拟合 `speed≈gain*(command-dead_zone)`，再把负值裁剪。换电池电压、载荷、地面和行进方向时可重新标定。课程 CSV 的 `command` 是归一化执行器输入，和上层 m/s 指令是两种量。

### 转向零点

在架空条件下确认正角使前轮朝左，并测保持直行时的转角零点。方向、机械限位和零位先用小命令验证。实际角度与舵机信号的映射要实测，之后在地面用低速短距离看直行误差。

## 代码示例

```c
// C11。两次采样的实际增量绝对值需小于 32768。
#include <stdint.h>
int32_t ticks_between(uint16_t old, uint16_t current) {
    uint16_t delta = (uint16_t)(current - old);
    return delta < 32768u ? (int32_t)delta : (int32_t)delta - 65536;
}
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

真实采样 CSV 表头 `command,measured_m_s`。用同一设置收集多个稳定的低速输入档，等待响应稳定后再记录轮速。

```bash
cc -std=c11 -Wall -Wextra feedback.c -o /tmp/course_feedback
/tmp/course_feedback
python3 practice.py
python3 practice.py --csv measured.csv
```

### 验收与动手修改

- C 样例核对正向和反向跨零。将半径改为新实测值，观察速度换算比例。
- 合成标定死区估计应在 0.08–0.15 范围。使用实际数据时写下拟合残差、拟合适用区间和转向零点。

## 相关代码

- C11 编码器回绕和低层速度换算。 [feedback.c](feedback.c)
- 速度响应参数估计与合成验证。 [practice.py](practice.py)

下一课。 [Lesson 36](../lesson36/README.md)
