TITLE = "Practical 7 – Bayesian Network for Diagnosis (pgmpy)"
CHOICES = ["Unknown", "Yes", "No"]
FIELDS = [
    {"name": "fever", "label": "Fever", "default": "Yes", "kind": "select", "options": CHOICES},
    {"name": "cough", "label": "Cough", "default": "Yes", "kind": "select", "options": CHOICES},
    {"name": "sneezing", "label": "Sneezing", "default": "Unknown", "kind": "select", "options": CHOICES},
]


def build():
    try:
        from pgmpy.models import DiscreteBayesianNetwork as Net
    except ImportError:
        from pgmpy.models import BayesianNetwork as Net
    from pgmpy.factors.discrete import TabularCPD

    yn = ["No", "Yes"]
    model = Net([("Flu", "Fever"), ("Flu", "Cough"), ("Allergy", "Cough"), ("Allergy", "Sneezing")])
    cpds = [
        TabularCPD("Flu", 2, [[0.9], [0.1]], state_names={"Flu": yn}),
        TabularCPD("Allergy", 2, [[0.8], [0.2]], state_names={"Allergy": yn}),
        TabularCPD("Fever", 2, [[0.95, 0.15], [0.05, 0.85]], evidence=["Flu"], evidence_card=[2],
                   state_names={"Fever": yn, "Flu": yn}),
        TabularCPD("Sneezing", 2, [[0.9, 0.2], [0.1, 0.8]], evidence=["Allergy"], evidence_card=[2],
                   state_names={"Sneezing": yn, "Allergy": yn}),
        TabularCPD("Cough", 2, [[0.95, 0.4, 0.3, 0.1], [0.05, 0.6, 0.7, 0.9]], evidence=["Flu", "Allergy"], evidence_card=[2, 2],
                   state_names={"Cough": yn, "Flu": yn, "Allergy": yn}),
    ]
    model.add_cpds(*cpds)
    model.check_model()
    return model


def run(v):
    from pgmpy.inference import VariableElimination

    model = build()
    infer = VariableElimination(model)
    evidence = {k.capitalize(): v[k] for k in ("fever", "cough", "sneezing") if v[k] != "Unknown"}
    lines = ["Network: Flu -> Fever, Flu -> Cough, Allergy -> Cough, Allergy -> Sneezing", "",
             "Evidence: " + (", ".join(f"{k}={x}" for k, x in evidence.items()) or "none"), ""]
    for var in ("Flu", "Allergy"):
        prior = infer.query([var], show_progress=False)
        post = infer.query([var], evidence=evidence, show_progress=False)
        lines.append(f"P({var})")
        for state, p0, p1 in zip(post.state_names[var], prior.values, post.values):
            lines.append(f"  {state:<4} prior = {p0:.4f}   posterior = {p1:.4f}")
        lines.append("")
    return "\n".join(lines)
