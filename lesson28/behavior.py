from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Decision:
    speed_m_s: float
    reason: str


def decide(now, lane_stamp, distance_m, distance_stamp, max_age=0.25):
    if not isfinite(now) or lane_stamp is None:
        return Decision(0, "lane_missing")
    if not isfinite(lane_stamp) or not 0 <= now - lane_stamp <= max_age:
        return Decision(0, "lane_stale")
    if (distance_m is None or not isfinite(distance_m) or distance_m < 0
            or distance_stamp is None or not 0 <= now - distance_stamp <= max_age):
        return Decision(0, "range_stale")
    if distance_m <= 0.42:
        return Decision(0, "obstacle_stop")
    if distance_m <= 0.95:
        return Decision(0.20, "obstacle_slow")
    return Decision(0.55, "follow")
