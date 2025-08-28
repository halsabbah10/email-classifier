import os
from typing import Tuple
import joblib
import numpy as np

ART_DIR = os.path.join(os.path.dirname(__file__), "artifacts")
VEC_PATH = os.path.join(ART_DIR, "vectorizer.joblib")
MODEL_PATH = os.path.join(ART_DIR, "model.joblib")
LABELS_PATH = os.path.join(ART_DIR, "labels.txt")

_vectorizer = None
_model = None
_labels = None

def _load():
    global _vectorizer, _model, _labels
    if _vectorizer is None or _model is None:
        _vectorizer = joblib.load(VEC_PATH)
        _model = joblib.load(MODEL_PATH)
        with open(LABELS_PATH, "r", encoding="utf-8") as f:
            _labels = [line.strip() for line in f if line.strip()]

def classify_text(text: str) -> Tuple[str, float]:
    _load()
    X = _vectorizer.transform([text])
    if hasattr(_model, "predict_proba"):
        proba = _model.predict_proba(X)[0]
        idx = int(np.argmax(proba))
        return _labels[idx], float(proba[idx])
    # Fallback
    pred = _model.predict(X)[0]
    return pred, 0.0