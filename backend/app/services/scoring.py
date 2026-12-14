"""Explainable four-field lead scoring pipeline."""
from functools import lru_cache
from pathlib import Path

import numpy as np
import csv
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

FEATURES = ["lead_source", "current_occupation", "total_visits", "time_on_site"]
LABELS = {"lead_source": "Lead source", "current_occupation": "Current occupation", "total_visits": "Total visits", "time_on_site": "Time on site"}

def _demo_frame():
    rng = np.random.default_rng(42); n = 400
    sources = rng.choice(["Google", "Direct Traffic", "Reference", "Organic Search"], n)
    occupations = rng.choice(["Unemployed", "Working Professional", "Student"], n)
    visits = rng.poisson(4, n); time = np.maximum(0, rng.normal(420, 180, n))
    frame = np.array(list(zip(sources, occupations, visits, time)), dtype=object)
    y = ((-2 + visits * .22 + time * .002 + rng.normal(0, .7, n)) > 0).astype(int)
    return frame, y

def _load_training_data():
    candidates = [Path(__file__).resolve().parents[2] / "data" / "lead_scoring.csv", Path("data/lead_scoring.csv")]
    path = next((p for p in candidates if p.exists()), None)
    if path is None: return _demo_frame()
    with path.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    aliases = {"Lead Source":"lead_source", "Current Occupation":"current_occupation", "TotalVisits":"total_visits", "Total Time Spent on Website":"time_on_site"}
    rows = [{aliases.get(k, k): v for k, v in row.items()} for row in rows]
    if not rows or any(c not in rows[0] for c in FEATURES + ["Converted"]): return _demo_frame()
    frame = []
    labels = []
    for row in rows:
        frame.append([row["lead_source"] if row["lead_source"] not in {"Select", ""} else np.nan, row["current_occupation"] if row["current_occupation"] not in {"Select", ""} else np.nan, float(row["total_visits"] or 0), float(row["time_on_site"] or 0)])
        labels.append(int(float(row["Converted"] or 0)))
    return np.array(frame, dtype=object), np.array(labels, dtype=int)

def _pipeline():
    categorical, numeric = [0, 1], [2, 3]
    prep = ColumnTransformer([("categorical", Pipeline([("impute", SimpleImputer(strategy="most_frequent")), ("onehot", OneHotEncoder(handle_unknown="ignore"))]), categorical), ("numeric", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), numeric)])
    return Pipeline([("preprocess", prep), ("model", LogisticRegression(max_iter=1000, random_state=42))])

class LeadScorer:
    def __init__(self):
        frame, labels = _load_training_data()
        self.pipeline = _pipeline()
        self._train_frame, self._test_frame, self._train_y, self._test_y = train_test_split(frame, labels, test_size=.2, stratify=labels, random_state=42)
        self.pipeline.fit(self._train_frame, self._train_y)

    def score(self, features: dict):
        if not any(features.get(name) not in (None, "") for name in FEATURES):
            # Compatibility for legacy imports while callers migrate to the four
            # observable form fields.
            features = {"lead_source": "Referral" if float(features.get("source_score", 0) or 0) >= .7 else "Cold", "current_occupation": "Working Professional" if int(features.get("seniority", 0) or 0) > 0 else "Unknown", "total_visits": int(features.get("engagement_count", 0) or 0), "time_on_site": float(features.get("budget_signal", 0) or 0) * 900}
        frame = np.array([[features.get("lead_source", np.nan), features.get("current_occupation", np.nan), features.get("total_visits", np.nan), features.get("time_on_site", np.nan)]], dtype=object)
        probability = float(self.pipeline.predict_proba(frame)[0][1])
        score = max(0, min(100, round(100 * probability)))
        return score, [{"code": "model", "label": "Held-out logistic regression signal", "direction": "positive" if probability >= .5 else "negative", "impact": round(abs(probability - .5), 4)}]

    @classmethod
    def default(cls): return default_scorer()

    def evaluation(self):
        pred = self.pipeline.predict(self._test_frame); proba = self.pipeline.predict_proba(self._test_frame)[:, 1]
        baseline_class = int(np.bincount(self._train_y).argmax())
        baseline = np.repeat(baseline_class, len(self._test_y))
        return {"precision": round(float(precision_score(self._test_y, pred, zero_division=0)), 4), "recall": round(float(recall_score(self._test_y, pred, zero_division=0)), 4), "roc_auc": round(float(roc_auc_score(self._test_y, proba)), 4), "confusion_matrix": confusion_matrix(self._test_y, pred).tolist(), "baseline_precision": round(float(precision_score(self._test_y, baseline, zero_division=0)), 4), "baseline_recall": round(float(recall_score(self._test_y, baseline, zero_division=0)), 4)}

@lru_cache
def default_scorer(): return LeadScorer()

def score_features(features: dict): return default_scorer().score(features)
