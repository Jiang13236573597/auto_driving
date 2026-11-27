"""Write a deterministic CSV from the perception topic inside a ROS 2 bag."""
import argparse
import csv
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("bag", type=Path)
    parser.add_argument("--storage", choices=["sqlite3", "mcap"], default="sqlite3")
    parser.add_argument("--out", type=Path, default=Path("output/lane.csv"))
    args = parser.parse_args()

    from rclpy.serialization import deserialize_message
    from rosbag2_py import ConverterOptions, SequentialReader, StorageOptions
    from std_msgs.msg import String

    reader = SequentialReader()
    reader.open(StorageOptions(uri=str(args.bag), storage_id=args.storage), ConverterOptions("", ""))
    status_topic = "/course/lane_status"
    topics = {item.name: item.type for item in reader.get_all_topics_and_types()}
    if topics.get(status_topic) != "std_msgs/msg/String":
        parser.error(f"Bag must contain {status_topic} as std_msgs/msg/String")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="") as file:
        rows = csv.writer(file)
        rows.writerow(["bag_ns", "stamp_ns", "valid", "offset_bird_px"])
        while reader.has_next():
            topic, blob, bag_time = reader.read_next()
            if topic == status_topic:
                data = json.loads(deserialize_message(blob, String).data)
                rows.writerow([bag_time, data["stamp_ns"], data["valid"], data["offset_bird_px"]])
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
