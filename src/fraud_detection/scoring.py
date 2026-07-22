from __future__ import annotations

from .models import FraudAssessment, Transaction


def heuristic_score(transaction: Transaction, features: dict[str, float]) -> FraudAssessment:
    """Transparent fallback used when no trained artifact is configured."""

    contributions = {
        "amount is much higher than the 30-day baseline": 0.20 if features["amount_ratio_30d"] >= 5 else 0,
        "transaction is card-not-present": 0.10 if features["card_not_present"] else 0,
        "transaction is far from the synthetic home location": 0.15 if features["distance_from_home_km"] >= 500 else 0,
        "high transaction velocity": 0.20 if features["transactions_last_hour"] >= 5 else 0,
        "recent declined attempts": 0.15 if features["declined_last_24h"] >= 2 else 0,
        "unusual transaction hour": 0.05 if features["unusual_hour"] else 0,
        "higher-risk merchant category": 0.10 if features["high_risk_merchant"] else 0,
        "cross-border transaction": 0.05 if features["cross_border"] else 0,
    }
    reasons = [reason for reason, value in contributions.items() if value]
    score = min(sum(contributions.values()), 1.0)
    if score >= 0.65:
        decision = "manual_review"
    elif score >= 0.35:
        decision = "step_up_verification"
    else:
        decision = "approve"
    return FraudAssessment(transaction.transaction_id, score, decision, reasons or ["No configured risk indicators"], "transparent-fallback-v1")
