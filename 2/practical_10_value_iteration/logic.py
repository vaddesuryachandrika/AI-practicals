TITLE = "Practical 10 – Value Iteration in a Grid World (MDP)"
FIELDS = [
    {"name": "grid", "label": "Grid (. free, # wall, G goal +1, X pit -1), cells separated by spaces", "default": ". . . G\n. # . X\n. . . .", "kind": "textarea", "rows": 4},
    {"name": "gamma", "label": "Discount factor (gamma)", "default": "0.9", "kind": "text"},
    {"name": "step", "label": "Reward per move", "default": "-0.04", "kind": "text"},
    {"name": "noise", "label": "Probability of slipping sideways", "default": "0.2", "kind": "text"},
]
ACTIONS = {"^": (-1, 0), "v": (1, 0), "<": (0, -1), ">": (0, 1)}
SIDES = {"^": ("<", ">"), "v": ("<", ">"), "<": ("^", "v"), ">": ("^", "v")}


def run(v):
    rows = [l.split() for l in v["grid"].strip().splitlines() if l.strip()]
    R, C = len(rows), len(rows[0])
    if any(len(r) != C for r in rows):
        raise ValueError("All rows must have the same number of cells")
    gamma, step, noise = float(v["gamma"]), float(v["step"]), float(v["noise"])
    states = [(r, c) for r in range(R) for c in range(C) if rows[r][c] != "#"]
    terminal = {(r, c): (1.0 if rows[r][c] == "G" else -1.0) for r, c in states if rows[r][c] in "GX"}
    V = {s: terminal.get(s, 0.0) for s in states}

    def move(s, a):
        nr, nc = s[0] + ACTIONS[a][0], s[1] + ACTIONS[a][1]
        return (nr, nc) if 0 <= nr < R and 0 <= nc < C and rows[nr][nc] != "#" else s

    def q(s, a):
        left, right = SIDES[a]
        return sum(p * (step + gamma * V[move(s, d)]) for d, p in ((a, 1 - noise), (left, noise / 2), (right, noise / 2)))

    iterations = 0
    while iterations < 2000:
        iterations += 1
        new, delta = dict(V), 0.0
        for s in states:
            if s in terminal:
                continue
            best = max(q(s, a) for a in ACTIONS)
            delta = max(delta, abs(best - V[s]))
            new[s] = best
        V = new
        if delta < 1e-6:
            break
    policy = {s: max(ACTIONS, key=lambda a: q(s, a)) for s in states if s not in terminal}
    vals, pol = [], []
    for r in range(R):
        vals.append("  ".join("  #####" if rows[r][c] == "#" else f"{V[(r, c)]:+7.3f}" for c in range(C)))
        pol.append("  ".join("#" if rows[r][c] == "#" else rows[r][c] if (r, c) in terminal else policy[(r, c)] for c in range(C)))
    return "\n".join([f"Converged after {iterations} iterations", "", "State values", *vals, "", "Optimal policy", *pol])
