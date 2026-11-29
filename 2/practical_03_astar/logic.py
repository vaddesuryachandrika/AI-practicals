import heapq

TITLE = "Practical 3 – A* Search on the 8-Puzzle with Different Heuristics"
FIELDS = [
    {"name": "start", "label": "Start state (9 numbers, 0 = blank)", "default": "2 8 3 1 6 4 7 0 5", "kind": "text"},
    {"name": "goal", "label": "Goal state", "default": "1 2 3 8 0 4 7 6 5", "kind": "text"},
]


def parse(s):
    t = tuple(int(x) for x in s.replace(",", " ").split())
    if sorted(t) != list(range(9)):
        raise ValueError("A state must contain each number from 0 to 8 exactly once")
    return t


def zero(s, g):
    return 0


def misplaced(s, g):
    return sum(1 for a, b in zip(s, g) if a and a != b)


def manhattan(s, g):
    pos = {v: i for i, v in enumerate(g)}
    return sum(abs(i // 3 - pos[v] // 3) + abs(i % 3 - pos[v] % 3) for i, v in enumerate(s) if v)


HEURISTICS = [
    ("Uniform cost (h = 0)", zero),
    ("Misplaced tiles", misplaced),
    ("Manhattan distance", manhattan),
]


def neighbors(s):
    i = s.index(0)
    r, c = divmod(i, 3)
    for dr, dc, name in ((-1, 0, "Up"), (1, 0, "Down"), (0, -1, "Left"), (0, 1, "Right")):
        nr, nc = r + dr, c + dc
        if 0 <= nr < 3 and 0 <= nc < 3:
            j = nr * 3 + nc
            l = list(s)
            l[i], l[j] = l[j], l[i]
            yield tuple(l), name


def inversions(t):
    a = [x for x in t if x]
    return sum(1 for i in range(len(a)) for j in range(i + 1, len(a)) if a[i] > a[j])


def solvable(s, g):
    return inversions(s) % 2 == inversions(g) % 2


def astar(start, goal, h):
    tie = 0
    heap = [(h(start, goal), 0, tie, start)]
    best = {start: 0}
    parent = {start: (None, None)}
    closed = set()
    expanded = 0
    while heap:
        f, g, _, cur = heapq.heappop(heap)
        if cur in closed:
            continue
        closed.add(cur)
        expanded += 1
        if cur == goal:
            path = []
            s = cur
            while parent[s][0] is not None:
                p, m = parent[s]
                path.append((m, s))
                s = p
            return path[::-1], expanded, g
        for nxt, m in neighbors(cur):
            ng = g + 1
            if ng < best.get(nxt, 10 ** 9):
                best[nxt] = ng
                parent[nxt] = (cur, m)
                tie += 1
                heapq.heappush(heap, (ng + h(nxt, goal), ng, tie, nxt))
    return None, expanded, None


def fmt(s):
    return "\n".join(" ".join(str(x) if x else "_" for x in s[i:i + 3]) for i in (0, 3, 6))


def run(v):
    start, goal = parse(v["start"]), parse(v["goal"])
    if not solvable(start, goal):
        return "This puzzle is not solvable."
    lines = ["Heuristic comparison", ""]
    best_path = None
    for name, h in HEURISTICS:
        path, expanded, cost = astar(start, goal, h)
        lines.append(f"{name:<24} solution length = {cost:<3} nodes expanded = {expanded}")
        best_path = path
    lines += ["", "Solution path (Manhattan distance)", "", "Start", fmt(start)]
    for i, (m, s) in enumerate(best_path, 1):
        lines += ["", f"Step {i}: {m}", fmt(s)]
    return "\n".join(lines)
