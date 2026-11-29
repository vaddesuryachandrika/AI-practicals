TITLE = "Practical 4 – Tic-Tac-Toe Agent using Minimax and Alpha-Beta Pruning"
FIELDS = [
    {"name": "board", "label": "Board (9 cells, row by row, use X, O and . for empty)", "default": "X . . . O . . . .", "kind": "text"},
    {"name": "player", "label": "Player to move", "default": "X", "kind": "select", "options": ["X", "O"]},
]
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]


def winner(b):
    for a, c, d in LINES:
        if b[a] != "." and b[a] == b[c] == b[d]:
            return b[a]
    return None


def other(p):
    return "O" if p == "X" else "X"


def minimax(b, turn, me, stats):
    stats[0] += 1
    w = winner(b)
    if w:
        return 10 if w == me else -10
    if "." not in b:
        return 0
    vals = []
    for i in range(9):
        if b[i] == ".":
            b[i] = turn
            vals.append(minimax(b, other(turn), me, stats))
            b[i] = "."
    return max(vals) if turn == me else min(vals)


def alphabeta(b, turn, me, alpha, beta, stats):
    stats[0] += 1
    w = winner(b)
    if w:
        return 10 if w == me else -10
    if "." not in b:
        return 0
    if turn == me:
        best = -99
        for i in range(9):
            if b[i] == ".":
                b[i] = turn
                best = max(best, alphabeta(b, other(turn), me, alpha, beta, stats))
                b[i] = "."
                alpha = max(alpha, best)
                if alpha >= beta:
                    break
        return best
    best = 99
    for i in range(9):
        if b[i] == ".":
            b[i] = turn
            best = min(best, alphabeta(b, other(turn), me, alpha, beta, stats))
            b[i] = "."
            beta = min(beta, best)
            if alpha >= beta:
                break
    return best


def evaluate(b, turn, algo):
    stats = [0]
    scores = {}
    for i in range(9):
        if b[i] == ".":
            b[i] = turn
            scores[i] = algo(b, turn, stats)
            b[i] = "."
    return scores, stats[0]


def mm(b, t, s):
    return minimax(b, other(t), t, s)


def ab(b, t, s):
    return alphabeta(b, other(t), t, -99, 99, s)


def show(b):
    return "\n".join(" ".join(b[i:i + 3]) for i in (0, 3, 6))


def result(b):
    w = winner(b)
    return f"{w} wins" if w else "Draw"


def run(v):
    b = [c for c in v["board"].upper().replace("_", ".").replace("-", ".") if c in "XO."]
    if len(b) != 9:
        raise ValueError("The board must have exactly 9 cells")
    turn = v["player"]
    if winner(b) or "." not in b:
        return "Game already over: " + result(b)
    s1, n1 = evaluate(b, turn, mm)
    s2, n2 = evaluate(b, turn, ab)
    move = max(s2, key=lambda k: (s2[k], -k))
    lines = [
        "Current board", show(b), "",
        f"Minimax nodes explored     : {n1}",
        f"Alpha-beta nodes explored  : {n2}",
        f"Nodes saved by pruning     : {n1 - n2}", "",
        "Move scores (row, col): score",
    ]
    for k in sorted(s2):
        lines.append(f"  ({k // 3 + 1}, {k % 3 + 1}): {s2[k]}")
    b[move] = turn
    lines += ["", f"Best move for {turn}: row {move // 3 + 1}, column {move % 3 + 1}", show(b), "", "Self-play from this position with both sides optimal"]
    t = other(turn)
    while not winner(b) and "." in b:
        sc, _ = evaluate(b, t, ab)
        m = max(sc, key=lambda k: (sc[k], -k))
        b[m] = t
        t = other(t)
    lines += [show(b), "Result: " + result(b)]
    return "\n".join(lines)
