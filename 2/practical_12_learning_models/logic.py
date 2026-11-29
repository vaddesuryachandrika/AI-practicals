TITLE = "Practical 12 – Comparing k-NN, Decision Tree, Naive Bayes and Perceptron"
FIELDS = [
    {"name": "dataset", "label": "Toy dataset", "default": "Iris", "kind": "select", "options": ["Iris", "Wine", "Breast cancer"]},
    {"name": "test_size", "label": "Test size (0.1 to 0.5)", "default": "0.3", "kind": "text"},
    {"name": "k", "label": "k for k-NN", "default": "5", "kind": "text"},
    {"name": "depth", "label": "Max depth of decision tree", "default": "3", "kind": "text"},
    {"name": "seed", "label": "Random seed", "default": "42", "kind": "text"},
]


def run(v):
    from sklearn.datasets import load_breast_cancer, load_iris, load_wine
    from sklearn.linear_model import Perceptron
    from sklearn.metrics import confusion_matrix
    from sklearn.model_selection import cross_val_score, train_test_split
    from sklearn.naive_bayes import GaussianNB
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.tree import DecisionTreeClassifier

    data = {"Iris": load_iris, "Wine": load_wine, "Breast cancer": load_breast_cancer}[v["dataset"]]()
    seed, test_size = int(v["seed"]), float(v["test_size"])
    if not 0.1 <= test_size <= 0.5:
        raise ValueError("Test size must be between 0.1 and 0.5")
    Xtr, Xte, ytr, yte = train_test_split(data.data, data.target, test_size=test_size, random_state=seed, stratify=data.target)
    models = {
        f"k-NN (k={int(v['k'])})": make_pipeline(StandardScaler(), KNeighborsClassifier(int(v["k"]))),
        f"Decision tree (depth={int(v['depth'])})": DecisionTreeClassifier(max_depth=int(v["depth"]), random_state=seed),
        "Naive Bayes": GaussianNB(),
        "Perceptron": make_pipeline(StandardScaler(), Perceptron(max_iter=1000, random_state=seed)),
    }
    lines = [f"Dataset: {v['dataset']}  samples = {len(data.data)}  features = {data.data.shape[1]}  classes = {len(data.target_names)}", "",
             f"{'Model':<26}{'Train acc':>10}{'Test acc':>10}{'5-fold CV':>11}", "-" * 57]
    details = []
    for name, m in models.items():
        m.fit(Xtr, ytr)
        pred = m.predict(Xte)
        cv = cross_val_score(m, data.data, data.target, cv=5).mean()
        lines.append(f"{name:<26}{m.score(Xtr, ytr):>10.3f}{m.score(Xte, yte):>10.3f}{cv:>11.3f}")
        details.append(f"{name}\n{confusion_matrix(yte, pred)}")
    return "\n".join(lines + ["", "Confusion matrices (test set)", ""] + details)
