"""Four-connected A* on (column, row) grid coordinates."""
from heapq import heappop, heappush


def inflate(blocked, width, height, radius=1):
    return {(x + dx, y + dy) for x, y in blocked
            for dx in range(-radius, radius + 1) for dy in range(-radius, radius + 1)
            if 0 <= x + dx < width and 0 <= y + dy < height}


def search(start, goal, width, height, blocked):
    def valid(cell):
        x, y = cell
        return 0 <= x < width and 0 <= y < height and cell not in blocked

    def heuristic(cell):
        return abs(goal[0] - cell[0]) + abs(goal[1] - cell[1])

    if not valid(start) or not valid(goal):
        return []
    frontier = [(heuristic(start), 0, start)]
    costs, parents = {start: 0}, {start: None}
    while frontier:
        _, cost, cell = heappop(frontier)
        if costs[cell] != cost:
            continue
        if cell == goal:
            path = []
            while cell is not None:
                path.append(cell)
                cell = parents[cell]
            return path[::-1]
        x, y = cell
        for adjacent in ((x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1)):
            next_cost = cost + 1
            if valid(adjacent) and next_cost < costs.get(adjacent, float("inf")):
                costs[adjacent], parents[adjacent] = next_cost, cell
                heappush(frontier, (next_cost + heuristic(adjacent), next_cost, adjacent))
    return []
