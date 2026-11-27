from astar import inflate, search


def main():
    width, height = 22, 13
    start, goal = (2, 2), (19, 10)
    wall = {(11, row) for row in range(height) if not 5 <= row <= 8}
    blocked = inflate(wall, width, height)
    path = search(start, goal, width, height, blocked)
    assert path[0] == start and path[-1] == goal
    assert not blocked.intersection(path)
    assert not search(start, goal, width, height, blocked | {(11, row) for row in range(height)})
    for y in range(height):
        print("".join("S" if (x, y) == start else "G" if (x, y) == goal else
                      "#" if (x, y) in blocked else "*" if (x, y) in path else "."
                      for x in range(width)))


if __name__ == "__main__":
    main()
