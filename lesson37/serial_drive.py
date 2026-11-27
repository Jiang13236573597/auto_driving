"""Optional transport for a controller that implements the documented protocol."""
class SerialDrive:
    def __init__(self, port):
        import serial

        self.link = serial.Serial(port, 115200, timeout=0.25, write_timeout=0.05)

    def arm(self):
        self.link.reset_input_buffer()
        self.link.write(b"ARM\n")
        if self.link.readline().strip() != b"ACK ARM":
            raise RuntimeError("Bottom controller did not acknowledge ARM")

    def send(self, speed, angle):
        packet = f"CMD {speed:.4f} {angle:.4f}\n".encode("ascii")
        if self.link.write(packet) != len(packet):
            raise OSError("Partial command write")

    def close(self):
        try:
            self.link.write(b"STOP\n")
        finally:
            self.link.close()
