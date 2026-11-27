from boxes import Detection, iou, letterbox_geometry, nms, restore_box


def main():
    geometry = letterbox_geometry(1200, 600, 640)
    box = restore_box((64, 224, 320, 416), 1200, 600, geometry)
    assert box == (120.0, 120.0, 600.0, 480.0)
    assert abs(iou((0, 0, 2, 2), (1, 0, 3, 2)) - 1 / 3) < 1e-9
    items = [Detection(box, 0.92, 2), Detection((119, 125, 606, 481), 0.71, 2),
             Detection((119, 125, 606, 481), 0.69, 0)]
    remaining = nms(items)
    assert remaining == [items[0], items[2]]
    print("Restored:", box)
    print("Kept by class-aware NMS:", remaining)


if __name__ == "__main__":
    main()
