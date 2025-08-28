import argparse, os, json
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
import joblib
import numpy as np
import matplotlib.pyplot as plt

def main(data_path: str, artifacts_dir: str):
    os.makedirs(artifacts_dir, exist_ok=True)
    df = pd.read_csv(data_path)
    df["text"] = (df["subject"].fillna("") + "\n" + df["body"].fillna(""))
    X = df["text"].values
    y = df["label"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    vec = TfidfVectorizer(ngram_range=(1,2), min_df=2, max_features=50000)
    Xtr = vec.fit_transform(X_train)
    Xte = vec.transform(X_test)

    clf = LogisticRegression(max_iter=1000, n_jobs=1, solver="lbfgs", multi_class="auto", random_state=42)
    clf.fit(Xtr, y_train)

    # Save artifacts
    joblib.dump(vec, os.path.join(artifacts_dir, "vectorizer.joblib"))
    joblib.dump(clf, os.path.join(artifacts_dir, "model.joblib"))
    labels = sorted(list(set(y)))
    with open(os.path.join(artifacts_dir, "labels.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(labels))

    # Evaluation
    y_pred = clf.predict(Xte)
    report = classification_report(y_test, y_pred, output_dict=True)
    with open(os.path.join(artifacts_dir, "metrics.json"), "w") as f:
        json.dump(report, f, indent=2)

    cm = confusion_matrix(y_test, y_pred, labels=labels)
    fig = plt.figure()
    plt.imshow(cm, interpolation="nearest")
    plt.title("Confusion Matrix")
    plt.xticks(range(len(labels)), labels, rotation=45)
    plt.yticks(range(len(labels)), labels)
    plt.tight_layout()
    plt.savefig(os.path.join(artifacts_dir, "confusion_matrix.png"))
    plt.close(fig)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", required=True)
    p.add_argument("--artifacts", required=True)
    args = p.parse_args()
    main(args.data, args.artifacts)