import re

TITLE = "Practical 9 – STRIPS Goal-Stack Planning for Blocks World"
FIELDS = [
    {"name": "init", "label": "Initial state", "default": "On(C,A) OnTable(A) OnTable(B) Clear(C) Clear(B) ArmEmpty", "kind": "textarea", "rows": 3},
    {"name": "goal", "label": "Goal", "default": "On(A,B) On(B,C)", "kind": "text"},
]


def parse_list(s):
    out = []
    for token in re.findall(r"\w+(?:\([^)]*\))?", s):
        m = re.fullmatch(r"(\w+)(?:\((.*)\))?", token)
        args = tuple(a.strip() for a in m.group(2).split(",")) if m.group(2) else ()
        out.append((m.group(1),) + args)
    return out


def fmt(f):
    return f[0] + ("(" + ",".join(f[1:]) + ")" if len(f) > 1 else "")


def op(name, *a):
    if name == "Stack":
        x, y = a
        return {"name": f"Stack({x},{y})", "pre": [("Holding", x), ("Clear", y)],
                "add": [("On", x, y), ("ArmEmpty",), ("Clear", x)], "del": [("Holding", x), ("Clear", y)]}
    if name == "Unstack":
        x, y = a
        return {"name": f"Unstack({x},{y})", "pre": [("On", x, y), ("Clear", x), ("ArmEmpty",)],
                "add": [("Holding", x), ("Clear", y)], "del": [("On", x, y), ("Clear", x), ("ArmEmpty",)]}
    if name == "Pickup":
        x = a[0]
        return {"name": f"Pickup({x})", "pre": [("OnTable", x), ("Clear", x), ("ArmEmpty",)],
                "add": [("Holding", x)], "del": [("OnTable", x), ("Clear", x), ("ArmEmpty",)]}
    x = a[0]
    return {"name": f"Putdown({x})", "pre": [("Holding", x)],
            "add": [("OnTable", x), ("Clear", x), ("ArmEmpty",)], "del": [("Holding", x)]}


def achievers(goal, state):
    k = goal[0]
    if k == "On":
        return [op("Stack", goal[1], goal[2])]
    if k == "OnTable":
        return [op("Putdown", goal[1])]
    if k == "Holding":
        x = goal[1]
        if ("OnTable", x) in state:
            return [op("Pickup", x)]
        return [op("Unstack", x, f[2]) for f in state if f[0] == "On" and f[1] == x]
    if k == "Clear":
        x = goal[1]
        return [op("Unstack", f[1], x) for f in state if f[0] == "On" and f[2] == x]
    if k == "ArmEmpty":
        return [op("Putdown", f[1]) for f in state if f[0] == "Holding"]
    return []


def plan(init, goals):
    state = set(init)
    stack = [("conj", list(goals))]
    steps, trace = [], []
    count = 0
    while stack:
        count += 1
        if count > 3000:
            raise ValueError("No plan found within the step limit")
        kind, item = stack.pop()
        if kind == "act":
            if not all(p in state for p in item["pre"]):
                raise ValueError("Preconditions of " + item["name"] + " do not hold")
            state -= set(item["del"])
            state |= set(item["add"])
            steps.append(item["name"])
        elif kind == "conj":
            if not all(g in state for g in item):
                stack.append(("conj", item))
                for g in reversed(item):
                    stack.append(("fact", g))
        else:
            if item in state:
                continue
            options = achievers(item, state)
            if not options:
                raise ValueError("Cannot achieve " + fmt(item))
            a = options[0]
            trace.append(f"Goal {fmt(item)} -> choose {a['name']}")
            stack.append(("act", a))
            stack.append(("conj", a["pre"]))
    return state, steps, trace


def run(v):
    init, goals = parse_list(v["init"]), parse_list(v["goal"])
    state, steps, trace = plan(init, goals)
    achieved = all(g in state for g in goals)
    lines = ["Initial state: " + ", ".join(fmt(f) for f in init), "Goal: " + ", ".join(fmt(g) for g in goals), "",
             f"Plan ({len(steps)} actions)"]
    lines += [f"  {i}. {s}" for i, s in enumerate(steps, 1)]
    lines += ["", "Final state: " + ", ".join(sorted(fmt(f) for f in state)), "Goal achieved: " + ("Yes" if achieved else "No"),
              "", "Goal-stack trace"] + ["  " + t for t in trace]
    return "\n".join(lines)
