from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    amount: float
    timestamp: datetime
    merchant_category: str
    country: str
    card_present: bool
    distance_from_home_km: float
    transactions_last_hour: int
    average_amount_30d: float
    declined_last_24h: int
    synthetic: bool = False

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "Transaction":
        return cls(
            transaction_id=str(value["transaction_id"]),
            amount=float(value["amount"]),
            timestamp=datetime.fromisoformat(str(value["timestamp"]).replace("Z", "+00:00")),
            merchant_category=str(value["merchant_category"]),
            country=str(value["country"]),
            card_present=bool(value["card_present"]),
            distance_from_home_km=float(value["distance_from_home_km"]),
            transactions_last_hour=int(value["transactions_last_hour"]),
            average_amount_30d=float(value["average_amount_30d"]),
            declined_last_24h=int(value["declined_last_24h"]),
            synthetic=bool(value.get("synthetic", False)),
        )


@dataclass(frozen=True)
class FraudAssessment:
    transaction_id: str
    risk_score: float
    decision: str
    reasons: list[str]
    model_version: str

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["risk_score"] = round(self.risk_score, 4)
        return result
