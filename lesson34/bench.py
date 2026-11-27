"""Hardware-independent actuator-side watchdog reference."""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Drive:
    speed: float = 0.0
    angle: float = 0.0


STOP = Drive()


class Watchdog:
    def __init__(self, ttl=0.20, max_speed=0.20, max_angle=0.45):
        self.ttl, self.max_speed, self.max_angle = ttl, max_speed, max_angle
        self.armed, self.emergency = False, False
        self.command, self.last_packet = STOP, None

    def arm(self):
        if self.emergency:
            return False
        self.armed, self.command, self.last_packet = True, STOP, None
        return True

    def disarm(self):
        self.armed, self.command, self.last_packet = False, STOP, None

    def set_emergency(self, pressed):
        self.emergency = pressed
        if pressed:
            self.disarm()

    def receive(self, now, drive):
        if not self.armed:
            return False
        if (not all(map(isfinite, (now, drive.speed, drive.angle))) or
                not 0 <= drive.speed <= self.max_speed or abs(drive.angle) > self.max_angle or
                (self.last_packet is not None and not 0 <= now - self.last_packet <= self.ttl)):
            self.disarm()
            return False
        self.command, self.last_packet = drive, now
        return True

    def tick(self, now):
        if not self.armed or self.last_packet is None:
            return STOP
        if not isfinite(now) or not 0 <= now - self.last_packet <= self.ttl:
            self.disarm()
            return STOP
        return self.command
