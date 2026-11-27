from dataclasses import dataclass
from math import isfinite


@dataclass
class LaneState:
    value: float | None
    stamp: float
    status: str


class LaneFilter:
    def __init__(self, alpha=0.35, hold_s=0.25, max_jump=35.0):
        if not 0 < alpha <= 1 or hold_s < 0 or max_jump <= 0:
            raise ValueError("Invalid lane filter parameters")
        self.alpha = alpha
        self.hold_s = hold_s
        self.max_jump = max_jump
        self.value = None
        self.last_valid = None
        self.last_frame = float("-inf")

    def update(self, stamp, observation):
        if not isfinite(stamp) or stamp <= self.last_frame:
            raise ValueError("Frame timestamps must increase")
        self.last_frame = stamp
        if self.last_valid is not None and stamp - self.last_valid > self.hold_s:
            self.value = self.last_valid = None
        if observation is not None and isfinite(observation) and (
            self.value is None or abs(observation - self.value) <= self.max_jump
        ):
            self.value = observation if self.value is None else (
                self.alpha * observation + (1 - self.alpha) * self.value
            )
            self.last_valid = stamp
            return LaneState(self.value, stamp, "fresh")
        status = "held" if self.value is not None else "missing"
        return LaneState(self.value, self.last_valid if self.value is not None else stamp, status)
