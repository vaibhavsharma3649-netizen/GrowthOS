from functools import lru_cache

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

FEATURES = [
    "source_score",
    "company_size",
    "seniority",
    "engagement_count",
    "has_phone",
    "budget_signal",
]

LABELS = {
    "source_score": "Source quality",
    "company_size": "Company size",
    "seniority": "Seniority",
    "engagement_count": "Engagement",
    "has_phone": "Phone provided",
    "budget_signal": "Budget signal",
}


class LeadScorer:
    def __init__(self):
        self.scaler = StandardScaler()
        self.model = LogisticRegression(max_iter=1000)
        self._train()

    def _train(self) -> None:
        rng = np.random.default_rng(42)
        n = 600
        source_score = rng.uniform(0, 1, n)
        company_size = rng.integers(10, 2000, n)
        seniority = rng.integers(0, 4, n)
        engagement_count = rng.integers(0, 12, n)
        has_phone = rng.integers(0, 2, n)
        budget_signal = rng.uniform(0, 1, n)

        logits = (
            -1.2
            + 2.2 * source_score
            + 1.3 * (company_size / 2000)
            + 1.1 * seniority
            + 0.7 * (engagement_count / 12)
            + 0.4 * has_phone
            + 1.6 * budget_signal
            + rng.normal(0, 0.5, n)
        )
        labels = (logits > 0.6).astype(int)
        matrix = np.column_stack(
            [
                source_score,
                company_size,
                seniority,
                engagement_count,
                has_phone,
                budget_signal,
            ]
        )
        scaled = self.scaler.fit_transform(matrix)
        self.model.fit(scaled, labels)

    def score(self, features: dict) -> tuple[int, list[dict]]:
        vector = np.array([[float(features.get(name, 0) or 0) for name in FEATURES]])
        scaled_matrix = self.scaler.transform(vector)
        scaled = scaled_matrix[0]
        probability = float(self.model.predict_proba(scaled_matrix)[0][1])
        score = max(0, min(100, round(100 * probability)))

        contributions = self.model.coef_[0] * scaled
        ranked = sorted(
            zip(FEATURES, contributions),
            key=lambda item: abs(item[1]),
            reverse=True,
        )[:2]
        reasons = [
            {
                "code": name,
                "label": LABELS[name],
                "direction": "positive" if impact >= 0 else "negative",
                "impact": round(float(impact), 4),
            }
            for name, impact in ranked
        ]
        return score, reasons

    @classmethod
    def default(cls) -> "LeadScorer":
        return default_scorer()


@lru_cache
def default_scorer() -> LeadScorer:
    return LeadScorer()


def score_features(features: dict) -> tuple[int, list[dict]]:
    return default_scorer().score(features)
