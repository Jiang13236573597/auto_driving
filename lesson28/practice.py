from behavior import decide


def main():
    for lane, distance, measurement, expected in (
        (9.95, 2, 9.96, "follow"),
        (9.95, 0.70, 9.96, "obstacle_slow"),
        (9.95, 0.40, 9.96, "obstacle_stop"),
        (None, 1.5, 9.96, "lane_missing"),
        (9.55, 1.5, 9.96, "lane_stale"),
        (9.95, 1.5, 9.55, "range_stale"),
        (10.1, 2, 9.96, "lane_stale"),
    ):
        result = decide(10, lane, distance, measurement)
        assert result.reason == expected
        print(result)


if __name__ == "__main__":
    main()
