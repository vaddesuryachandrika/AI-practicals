TITLE = "Practical 8 – Mini AI Application: Sentiment Classifier with Ethics and Explainability Report"
FIELDS = [
    {"name": "text", "label": "Enter a review or sentence", "default": "The app is fast and the design is wonderful", "kind": "textarea", "rows": 3},
]
DATA = [
    ("I love this app, it works great", 1), ("Wonderful design and very easy to use", 1),
    ("Fast, reliable and helpful", 1), ("Excellent support and amazing features", 1),
    ("The best update so far, really happy", 1), ("Smooth experience and beautiful interface", 1),
    ("Great value, I recommend it", 1), ("Very useful and simple to understand", 1),
    ("Brilliant results and friendly team", 1), ("Superb quality, works perfectly", 1),
    ("I enjoy using it every day", 1), ("Impressive speed and accurate output", 1),
    ("I hate this app, it keeps crashing", 0), ("Terrible design and very confusing", 0),
    ("Slow, buggy and useless", 0), ("Awful support and broken features", 0),
    ("The worst update so far, really disappointed", 0), ("Laggy experience and ugly interface", 0),
    ("Bad value, I do not recommend it", 0), ("Very confusing and hard to understand", 0),
    ("Horrible results and rude team", 0), ("Poor quality, nothing works", 0),
    ("I regret installing it", 0), ("Disappointing speed and wrong output", 0),
]
ETHICS = [
    "Bias: the model learns only from 24 hand-written sentences, so it can misjudge slang, sarcasm, dialects and other languages.",
    "Privacy: user text should not be stored or shared without consent, and personal data should be removed before training.",
    "Explainability: Naive Bayes exposes per-word evidence, which is shown above so a person can check why a label was given.",
    "Safety: the output is a probability, not a fact, and important decisions should keep a human in the loop.",
]


def run(v):
    from sklearn.feature_extraction.text import CountVectorizer
    from sklearn.model_selection import cross_val_score
    from sklearn.naive_bayes import MultinomialNB
    from sklearn.pipeline import make_pipeline

    texts = [t for t, _ in DATA]
    labels = [y for _, y in DATA]
    pipe = make_pipeline(CountVectorizer(), MultinomialNB())
    cv = cross_val_score(pipe, texts, labels, cv=4).mean()
    pipe.fit(texts, labels)
    text = v["text"].strip()
    if not text:
        raise ValueError("Please enter some text")
    proba = pipe.predict_proba([text])[0]
    vec, clf = pipe.steps[0][1], pipe.steps[1][1]
    vocab = vec.vocabulary_
    ratio = clf.feature_log_prob_[1] - clf.feature_log_prob_[0]
    words = {w for w in vec.build_analyzer()(text) if w in vocab}
    ev = sorted(((w, ratio[vocab[w]]) for w in words), key=lambda x: -abs(x[1]))
    lines = [
        f"Prediction: {'Positive' if proba[1] >= 0.5 else 'Negative'}",
        f"P(negative) = {proba[0]:.3f}   P(positive) = {proba[1]:.3f}",
        f"Cross-validated accuracy on training data: {cv:.2f}", "",
        "Words that influenced the result (log-odds toward positive)",
    ]
    lines += [f"  {w:<12} {r:+.2f}" for w, r in ev] or ["  No known words in the input"]
    lines += ["", "Ethics and explainability report"] + ["- " + e for e in ETHICS]
    return "\n".join(lines)
