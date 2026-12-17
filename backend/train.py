"""Train the model and save it with its test metrics. Run: python -m backend.train"""
import csv
import warnings
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline

from .india_data import make
from .normalizer import normalize

warnings.filterwarnings("ignore", category=FutureWarning)

DIR = Path(__file__).parent
MODEL_PATH = DIR / "scamshield.joblib"


def train():
    df = pd.read_csv(DIR / "data/sms.tsv", sep="\t", names=["label", "text"], quoting=csv.QUOTE_NONE)
    X = df.text.map(normalize).tolist()
    y = (df.label == "spam").astype(int).tolist()
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    def build(x, labels, india):
        pipe = Pipeline([
            ("tfidf", FeatureUnion([
                ("word", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
                ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2, sublinear_tf=True)),
            ])),
            ("clf", LogisticRegression(C=5, class_weight="balanced", max_iter=1000)),
        ])
        return pipe.fit(x + [normalize(t) for t, _ in india], labels + [l for _, l in india])

    def score(truth, pred):
        return {"n": len(truth), "accuracy": accuracy_score(truth, pred),
                "precision": precision_score(truth, pred), "recall": recall_score(truth, pred)}

    print("Evaluating...")
    base = build(Xtr, ytr, make(fold=0)[0])
    metrics = {"UCI test set": score(yte, base.predict(Xte))}
    truth, pred = [], []
    for fold in range(4):  # every Indian template is tested once by a model that never saw it
        itr, ite = make(fold=fold)
        m = build(Xtr, ytr, itr)
        truth += [l for _, l in ite]
        pred += list(m.predict([normalize(t) for t, _ in ite]))
    metrics["Indian, unseen templates (synthetic)"] = score(truth, pred)

    pipe = build(Xtr, ytr, make()[0])  # the model the app uses is trained on all templates
    joblib.dump({"model": pipe, "metrics": metrics}, MODEL_PATH)
    for k, v in metrics.items():
        print(k, {a: round(b, 3) for a, b in v.items()})


if __name__ == "__main__":
    train()
