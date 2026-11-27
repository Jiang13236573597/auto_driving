from math import isfinite


class Interlock:
    def __init__(self, max_age=0.20):
        self.max_age = max_age
        self.enabled = False

    def step(self, now, capture_stamp, lane_found, link_ok, emergency=False, enable=False):
        if emergency:
            reason = "emergency"
        elif not link_ok:
            reason = "link_lost"
        elif (capture_stamp is None or not isfinite(capture_stamp) or
              not isfinite(now) or not 0 <= now - capture_stamp <= self.max_age):
            reason = "capture_stale"
        elif not lane_found:
            reason = "lane_missing"
        else:
            if enable:
                self.enabled = True
            return "moving" if self.enabled else "waiting_enable"
        self.enabled = False
        return reason
