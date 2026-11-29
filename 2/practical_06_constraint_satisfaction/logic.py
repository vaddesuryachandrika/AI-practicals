TITLE = "Practical 6 – Constraint Satisfaction (Backtracking, Forward Checking, AC-3)"
FIELDS = [
    {"name": "problem", "label": "Problem", "default": "N-Queens", "kind": "select", "options": ["Map coloring (Australia)", "N-Queens", "Sudoku"]},
    {"name": "n", "label": "N for N-Queens (4 to 30)", "default": "8", "kind": "text"},
    {"name": "sudoku", "label": "Sudoku (81 digits, 0 or . for blank)", "default": "530070000600195000098000060800060003400803001700020006060000280000419005000080079", "kind": "text"},
]


def ac3(doms, nb, ok):
    q = [(a, b) for a in doms for b in nb[a]]
    while q:
        a, b = q.pop()
        keep = [x for x in doms[a] if any(ok(a, x, b, y) for y in doms[b])]
        if len(keep) < len(doms[a]):
            doms[a] = keep
            if not keep:
                return False
            q.extend((c, a) for c in nb[a] if c != b)
    return True


def solve(doms, nb, ok, stats):
    assignment = {}

    def forward(var, val, d):
        new = {k: list(x) for k, x in d.items()}
        new[var] = [val]
        for n in nb[var]:
            if n in assignment:
                continue
            new[n] = [y for y in new[n] if ok(var, val, n, y)]
            if not new[n]:
                return None
        return new

    def bt(d):
        if len(assignment) == len(d):
            return True
        var = min((x for x in d if x not in assignment), key=lambda x: len(d[x]))
        for val in d[var]:
            stats["assignments"] += 1
            assignment[var] = val
            nd = forward(var, val, d)
            if nd is not None and bt(nd):
                return True
            del assignment[var]
        stats["backtracks"] += 1
        return False

    return dict(assignment) if bt(doms) else None


def map_problem():
    names = ["WA", "NT", "SA", "Q", "NSW", "V", "T"]
    edges = [("WA", "NT"), ("WA", "SA"), ("NT", "SA"), ("NT", "Q"), ("SA", "Q"), ("SA", "NSW"), ("SA", "V"), ("Q", "NSW"), ("NSW", "V")]
    nb = {x: [] for x in names}
    for a, b in edges:
        nb[a].append(b)
        nb[b].append(a)
    doms = {x: ["Red", "Green", "Blue"] for x in names}
    return doms, nb, (lambda a, x, b, y: x != y), (lambda s: "\n".join(f"{k}: {s[k]}" for k in names))


def queens_problem(n):
    idx = list(range(n))
    nb = {i: [j for j in idx if j != i] for i in idx}
    doms = {i: list(range(n)) for i in idx}
    ok = lambda a, x, b, y: x != y and abs(x - y) != abs(a - b)
    render = lambda s: "\n".join(" ".join("Q" if s[c] == r else "." for c in idx) for r in idx)
    return doms, nb, ok, render


def sudoku_problem(text):
    cells = [c for c in text if c in "0123456789."]
    if len(cells) != 81:
        raise ValueError("Sudoku needs exactly 81 cells")
    vs = [(r, c) for r in range(9) for c in range(9)]
    doms = {v: ([int(ch)] if ch not in "0." else list(range(1, 10))) for v, ch in zip(vs, cells)}
    nb = {(r, c): [(a, b) for a, b in vs if (a, b) != (r, c) and (a == r or b == c or (a // 3 == r // 3 and b // 3 == c // 3))] for r, c in vs}
    render = lambda s: "\n".join(" ".join(str(s[(r, c)]) for c in range(9)) for r in range(9))
    return doms, nb, (lambda a, x, b, y: x != y), render


def run(v):
    p = v["problem"]
    if p.startswith("Map"):
        doms, nb, ok, render = map_problem()
    elif p == "N-Queens":
        n = int(v["n"])
        if not 4 <= n <= 30:
            raise ValueError("N must be between 4 and 30")
        doms, nb, ok, render = queens_problem(n)
    else:
        doms, nb, ok, render = sudoku_problem(v["sudoku"])
    stats = {"assignments": 0, "backtracks": 0}
    if not ac3(doms, nb, ok):
        return "No solution: arc consistency emptied a domain."
    sol = solve(doms, nb, ok, stats)
    if sol is None:
        return "No solution found."
    return "\n".join([
        f"Problem: {p}", "",
        render(sol), "",
        "Techniques: AC-3 preprocessing, backtracking, MRV variable ordering, forward checking",
        f"Assignments tried: {stats['assignments']}",
        f"Backtracks: {stats['backtracks']}",
    ])
