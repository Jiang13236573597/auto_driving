# Lesson 26 · Pure Pursuit 横向跟踪与 C++ 移植

从车体系中的前视点计算转向角，用 Python 比较轨迹，再用 C++ 做数值对照和 ROS 2 节点练习。

## 流程图

```mermaid
flowchart LR
    n0["全局参考路径"]
    n1["变换到后轴车体系"]
    n2["选择前方目标点"]
    n3["由圆弧求曲率和转角"]
    n4["比较误差和双语言输出"]
    n0 --> n1 --> n2 --> n3 --> n4
```

全局参考路径 → 变换到后轴车体系 → 选择前方目标点 → 由圆弧求曲率和转角 → 比较误差和双语言输出。

## 知识点

### 圆弧几何

在后轴坐标下，目标为 `(x,y)`，前向为 x、左向为 y，`Ld²=x²+y²`。与车辆当前朝向相切且通过目标点的圆弧曲率为 `2*y/Ld²`，前轮转角为 `atan(L*kappa)`。同样距离下，左侧目标产生正转角。

### 前视距离与路径顺序

从当前位置附近沿路径顺序找车辆前方的点，再选达到前视距离的第一个。短前视能快速纠偏，也更容易抖动。长前视更平顺但容易切弯。路径点全部在车后或缺失时报告无目标。

### Python 和 C++ 的边界

两种实现共享轴距、符号、前视约定和限幅，测试正负、零偏差和饱和用例。C++ ROS 2 演示节点订阅带时间和坐标系的 `PointStamped`，输出转角示例，不接实际底盘。

## 代码示例

```cpp
// pursuit.hpp
const auto steering = steering_for_point(0.80, 0.25);
if (steering) {
    std::cout << *steering << '\n';
}
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

离线运行时，Python 会在找到 C++ 编译器时一并构建和比对四个目标。可单独运行这两条命令。

```bash
python3 practice.py
c++ -std=c++17 -Wall -Wextra pursuit.cpp -o /tmp/course_pursuit
/tmp/course_pursuit 0.80 0.25
```

有 ROS 2 和 colcon 时做节点实验。

```bash
cd ros_ws
colcon build
source install/setup.bash
ros2 run course_pursuit pursuit_node
# 另一个 ROS 终端先订阅输出
ros2 topic echo /course/steering_example
# 再在一个 ROS 终端发布本时钟下的目标
ros2 topic pub --once /course/lookahead_point geometry_msgs/msg/PointStamped \
  '{header: {stamp: now, frame_id: base_link}, point: {x: 0.8, y: 0.25}}'
```

### 验收与动手修改

- 核对 `pursuit.svg`，比较三种前视距离的 RMS 和切弯表现。C++ 与 Python 数值计算结果应一致到示例公差。
- 将 C++ 节点的测试目标改成 `y=-0.25`，检查转角符号。再把 `frame_id` 换成 `map`，节点应拒绝未经转换的点。

## 相关代码

- Python 版目标选择和转向计算。 [pursuit.py](pursuit.py)
- C++ 数值实现。 [pursuit.hpp](pursuit.hpp)
- 可离线编译的 C++ 演示。 [pursuit.cpp](pursuit.cpp)
- ROS 2 C++ 消息实验。 [ros_ws/src/course_pursuit/pursuit_node.cpp](ros_ws/src/course_pursuit/pursuit_node.cpp)
- 轨迹比较及 Python/C++ 对照。 [practice.py](practice.py)

## 外部资料摘要

- 报告推导了通过车辆切线与前视点求跟踪圆弧的过程，并讨论了前视参数与跟踪性能的关系。 [Coulter Pure Pursuit 技术报告](https://www.ri.cmu.edu/publication_view.html?pub_id=278)

下一课。 [Lesson 27](../lesson27/README.md)
