from __future__ import annotations

from pathlib import Path
from typing import Any

from .features import build_features, feature_vector
from .models import FraudAssessment, Transaction
from .scoring import heuristic_score


class FraudDetectionService:
    def __init__(self, model_path: str | Path | None = None) -> None:
        self.artifact: dict[str, Any] | None = None
        if model_path:
            try:
                import joblib
            except ImportError as exc:
                raise RuntimeError("Loading trained models requires joblib") from exc
            self.artifact = joblib.load(model_path)

    def assess(self, transaction: Transaction) -> FraudAssessment:
        if not transaction.synthetic:
            raise ValueError("This public demo accepts synthetic transactions only")
        features = build_features(transaction)
        if self.artifact is None:
            return heuristic_score(transaction, features)
        classifier = self.artifact["classifier"]
        anomaly = self.artifact.get("anomaly_detector")
        classifier_score = float(classifier.predict_proba([feature_vector(features)])[0][1])
        anomaly_score = 0.0
        if anomaly is not None:
            raw = float(-anomaly.decision_function([feature_vector(features)])[0])
            anomaly_score = max(0.0, min(1.0, raw + 0.5))
        combined = 0.85 * classifier_score + 0.15 * anomaly_score
        threshold = float(self.artifact.get("threshold", 0.5))
        decision = "manual_review" if combined >= threshold else "approve"
        return FraudAssessment(
            transaction.transaction_id,
            combined,
            decision,
            ["Supervised classification score", "Isolation-based anomaly signal"],
            str(self.artifact.get("model_version", "trained-model")),
        )
