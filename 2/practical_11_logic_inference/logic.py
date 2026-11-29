TITLE = "Practical 11 – Propositional Logic Inference using Resolution"
FIELDS = [
    {"name": "kb", "label": "Knowledge base (one formula per line; use ~ for NOT, & for AND, | for OR, >> for IMPLIES, Equivalent(a,b))", "default": "(Burglary | Earthquake) >> Alarm\nAlarm >> NeighbourCalls\nNeighbourCalls >> OwnerWorried\nBurglary", "kind": "textarea", "rows": 6},
    {"name": "query", "label": "Query", "default": "OwnerWorried", "kind": "text"},
]


def lit(x):
    from sympy import Not
    return "~" + str(x.args[0]) if isinstance(x, Not) else str(x)


def neg(l):
    return l[1:] if l.startswith("~") else "~" + l


def to_clauses(formula):
    from sympy import And, Or
    from sympy.logic.boolalg import to_cnf
    out = []
    for c in And.make_args(to_cnf(formula, simplify=False)):
        out.append(frozenset(lit(x) for x in Or.make_args(c)))
    return out


def show(c):
    return "{" + ", ".join(sorted(c)) + "}" if c else "{} (empty clause)"


def resolve(c1, c2):
    out = []
    for l in c1:
        if neg(l) in c2:
            r = (c1 - {l}) | (c2 - {neg(l)})
            if not any(neg(x) in r for x in r):
                out.append(frozenset(r))
    return out


def refute(clauses):
    known = set(clauses)
    steps = []
    while True:
        items = list(known)
        new = set()
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                for r in resolve(items[i], items[j]):
                    if r not in known and r not in new:
                        steps.append(f"{show(items[i])} + {show(items[j])} => {show(r)}")
                        if not r:
                            return True, steps
                        new.add(r)
        if not new:
            return False, steps
        known |= new


def run(v):
    from sympy import And, Not, sympify
    from sympy import Equivalent, Implies
    from sympy.logic.inference import satisfiable

    ns = {"Equivalent": Equivalent, "Implies": Implies}
    kb = [sympify(l.strip(), locals=ns) for l in v["kb"].splitlines() if l.strip()]
    q = sympify(v["query"].strip(), locals=ns)
    clauses = []
    for f in kb:
        clauses += to_clauses(f)
    neg_q = to_clauses(Not(q))
    entailed, steps = refute(clauses + neg_q)
    check = not satisfiable(And(*kb, Not(q)))
    lines = ["Knowledge base"] + ["  " + str(f) for f in kb]
    lines += ["", "Clauses (CNF)"] + ["  " + show(c) for c in clauses]
    lines += ["", "Negated query: " + ", ".join(show(c) for c in neg_q), "", "Resolution steps"]
    lines += ["  " + s for s in steps[:60]]
    lines += ["", f"Resolution result: KB entails '{q}' = {'YES' if entailed else 'NO'}",
              f"Satisfiability cross-check: {'YES' if check else 'NO'}"]
    return "\n".join(lines)
