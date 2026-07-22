from __future__ import annotations

from .models import Transaction


FEATURE_NAMES = [
    "amount",
    "amount_ratio_30d",
    "card_not_present",
    "distance_from_home_km",
    "transactions_last_hour",
    "declined_last_24h",
    "unusual_hour",
    "high_risk_merchant",
    "cross_border",
]

HIGH_RISK_MERCHANTS = {"crypto", "wire_transfer", "gift_cards", "online_gambling"}


def build_features(transaction: Transaction, *, home_country: str = "US") -> dict[str, float]:
    baseline = max(transaction.average_amount_30d, 1.0)
    return {
        "amount": transaction.amount,
        "amount_ratio_30d": transaction.amount / baseline,
        "card_not_present": float(not transaction.card_present),
        "distance_from_home_km": transaction.distance_from_home_km,
        "transactions_last_hour": float(transaction.transactions_last_hour),
        "declined_last_24h": float(transaction.declined_last_24h),
        "unusual_hour": float(transaction.timestamp.hour < 5),
        "high_risk_merchant": float(transaction.merchant_category.casefold() in HIGH_RISK_MERCHANTS),
        "cross_border": float(transaction.country.casefold() != home_country.casefold()),
    }


def feature_vector(features: dict[str, float]) -> list[float]:
    return [features[name] for name in FEATURE_NAMES]
