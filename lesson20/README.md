# Lesson 20 · rosbag2 记录、回放和可复现实验

把图像与感知结果的调试过程保留下来。在重复回放时比较输入与输出，而不依赖反复采集。

## 流程图

```mermaid
flowchart LR
    n0["启动发布和感知节点"]
    n1["订阅并记录 bag"]
    n2["重播同一图像"]
    n3["导出稳定字段"]
    n4["比较回放结果"]
    n0 --> n1 --> n2 --> n3 --> n4
```

启动发布和感知节点 → 订阅并记录 bag → 重播同一图像 → 导出稳定字段 → 比较回放结果。

## 知识点

### 录包与输出接口

rosbag2 记录话题上的序列化消息和存储时间，文件附带话题类型和存储元数据。课程显式选择 `sqlite3`，也接受传入 `mcap` 的其他包。保存原始输入可重跑算法，保存结果能定位偏差来自哪一版程序。

### 时间轴与 ROS 时钟

消息源时间在 `header` 内，本课结果保存在 `stamp_ns`，存储时间由 bag 给出。回放能按记录时间安排发布，并可提供 `/clock`。使用仿真时钟时，所有需要比较时间的节点都使用 `use_sim_time`，并确认 bag 时钟和原始 header 的时间基线。

### 复现实验的变量

回放只发布图像话题，否则录下的旧感知结果会与新节点输出混在一起。比较 `valid`、偏差和源时间，对处理耗时和首次发现丢帧单独说明。默认合成素材是无障碍弯道，可把发布脚本的场景改为 `occluded` 捕获一次丢线。

## 代码示例

```python
from rosbag2_py import SequentialReader, StorageOptions, ConverterOptions

reader = SequentialReader()
reader.open(StorageOptions(uri='output/original', storage_id='sqlite3'),
            ConverterOptions('', ''))
print([(topic.name, topic.type) for topic in reader.get_all_topics_and_types()])
```

## 运行练习

命令在本课目录执行。默认产物写到本课的 `output/`。

不同终端用相同 ROS 发行版和 `ROS_DOMAIN_ID`。如缺少命令，安装对应发行版的 `rosbag2`、`rosbag2-storage-sqlite3` 与 `rosbag2-py` 包。启动发布和感知，再录够几秒后 Ctrl+C。

```bash
ros2 launch ./capture.launch.py
# 第二个终端
ros2 bag record -s sqlite3 -o output/original /course/image /course/lane_status
/usr/bin/python3 practice.py output/original
# 停止原 launch，单独启动感知
/usr/bin/python3 ../lesson18/practice.py
# 第二个终端先开始记录结果，再回放原始图像
ros2 bag record -s sqlite3 -o output/rerun /course/lane_status
# 第三个终端
ros2 bag play output/original --topics /course/image
# 停止记录后导出第二份结果
/usr/bin/python3 practice.py output/rerun --out output/rerun.csv
```

### 验收与动手修改

- 查看两份 CSV，按 `stamp_ns` 关联同一图像的输出。确认 `valid`、`offset_bird_px` 一致到你设定的公差，另外记录没匹配上的帧。
- 改变一次 Lesson 7 的拟合阈值，再回放同一个包，说明哪几帧不同。重复录包使用新的目录名。

## 相关代码

- 同时启动生成图像与感知节点。 [capture.launch.py](capture.launch.py)
- 从包中提取时间、有效状态和偏差。 [practice.py](practice.py)

## 外部资料摘要

- 项目文档说明录制、回放、存储插件、按话题筛选、回放时钟和 QoS。存储时间和消息内容在回放比对中承担不同角色。 [ROS 2 rosbag2 项目](https://github.com/ros2/rosbag2)

下一课。 [Lesson 21](../lesson21/README.md)
