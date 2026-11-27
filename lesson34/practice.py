from bench import Drive, STOP, Watchdog


def main():
    controller = Watchdog()
    command = Drive(0.15, -0.12)
    assert controller.tick(0.0) == STOP
    assert not controller.receive(0.0, command)
    assert controller.arm()
    assert controller.receive(0.02, command)
    assert controller.tick(0.10) == command
    assert controller.tick(0.30) == STOP and not controller.armed
    assert not controller.receive(0.31, command)
    assert controller.arm() and controller.receive(0.34, command)
    controller.set_emergency(True)
    assert controller.tick(0.35) == STOP and not controller.arm()
    controller.set_emergency(False)
    assert controller.tick(0.36) == STOP and controller.arm()
    assert not controller.receive(0.40, Drive(1.0, 0.0))
    assert not controller.armed
    print("Power-on, command timeout, latched stop, physical e-stop input and bounds checked in mock.")


if __name__ == "__main__":
    main()
