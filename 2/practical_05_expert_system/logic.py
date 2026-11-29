TITLE = "Practical 5 – Rule-Based Expert System for Medical Advisory"
FIELDS = [
    {"name": "symptoms", "label": "Symptoms (comma separated: fever, cough, body_ache, fatigue, runny_nose, sneezing, sore_throat, itchy_eyes, headache, nausea, light_sensitivity, rash, joint_pain)", "default": "fever, cough, body_ache, fatigue", "kind": "textarea", "rows": 3},
    {"name": "goal", "label": "Goal for backward chaining", "default": "flu", "kind": "select", "options": ["flu", "common_cold", "allergy", "migraine", "dengue_suspected"]},
]
RULES = [
    ("R1", {"fever", "cough"}, "respiratory_infection"),
    ("R2", {"respiratory_infection", "body_ache", "fatigue"}, "flu"),
    ("R3", {"runny_nose", "sneezing", "sore_throat"}, "common_cold"),
    ("R4", {"sneezing", "itchy_eyes", "runny_nose"}, "allergy"),
    ("R5", {"headache", "nausea", "light_sensitivity"}, "migraine"),
    ("R6", {"fever", "rash", "joint_pain"}, "dengue_suspected"),
    ("R7", {"flu"}, "advice: rest, drink fluids and consult a doctor"),
    ("R8", {"common_cold"}, "advice: rest, warm fluids and steam inhalation"),
    ("R9", {"allergy"}, "advice: avoid allergens and consider an antihistamine"),
    ("R10", {"migraine"}, "advice: rest in a dark quiet room and hydrate"),
    ("R11", {"dengue_suspected"}, "advice: get a blood test immediately"),
]
DISEASES = ["flu", "common_cold", "allergy", "migraine", "dengue_suspected"]


def forward(facts):
    facts = set(facts)
    trace = []
    changed = True
    while changed:
        changed = False
        for name, conds, concl in RULES:
            if concl not in facts and conds <= facts:
                facts.add(concl)
                trace.append(f"{name}: IF {', '.join(sorted(conds))} THEN {concl}")
                changed = True
    return facts, trace


def backward(goal, facts, depth=0):
    pad = "  " * depth
    if goal in facts:
        return True, [f"{pad}{goal}: known fact"]
    lines = []
    for name, conds, concl in RULES:
        if concl == goal:
            lines.append(f"{pad}{goal}: trying {name}")
            ok = True
            for c in sorted(conds):
                r, l = backward(c, facts, depth + 1)
                lines += l
                if not r:
                    ok = False
                    break
            if ok:
                return True, lines
    return False, lines + [f"{pad}{goal}: cannot be proven"]


def run(v):
    facts = {s.strip().lower().replace(" ", "_") for s in v["symptoms"].split(",") if s.strip()}
    derived, trace = forward(facts)
    found = [d for d in DISEASES if d in derived]
    advice = [f for f in derived if f.startswith("advice:")]
    ok, bt = backward(v["goal"], facts)
    lines = ["Known facts: " + ", ".join(sorted(facts)), "", "Forward chaining (explanation facility)"]
    lines += trace or ["No rule fired"]
    lines += ["", "Possible conditions: " + (", ".join(found) if found else "none identified")]
    lines += sorted(advice)
    lines += ["", f"Backward chaining for goal '{v['goal']}': {'PROVEN' if ok else 'NOT PROVEN'}"] + bt
    lines += ["", "Educational demo only, not medical advice."]
    return "\n".join(lines)
