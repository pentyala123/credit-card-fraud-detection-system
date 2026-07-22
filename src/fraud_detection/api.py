from __future__ import annotations

import os
from typing import Any

try:
    from fastapi import FastAPI, HTTPException
    from pydantic import BaseModel, Field
except ImportError as exc:  # pragma: no cover
    raise RuntimeError("API dependencies missing. Run: pip install -e '.[api]'") from exc

from .models import Transaction
from .service import FraudDetectionService


service = FraudDetectionService(os.getenv("FRAUD_MODEL_PATH"))
app = FastAPI(
    title="Credit Card Fraud Detection System",
    version="0.1.0",
    description="Synthetic-data classification and anomaly-detection portfolio demonstration.",
)


class TransactionRequest(BaseModel):
    transaction_id: str
    amount: float = Field(gt=0)
    timestamp: str
    merchant_category: str
    country: str = Field(min_length=2, max_length=3)
    card_present: bool
    distance_from_home_km: float = Field(ge=0)
    transactions_last_hour: int = Field(ge=0)
    average_amount_30d: float = Field(gt=0)
    declined_last_24h: int = Field(ge=0)
    synthetic: bool


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "mode": "synthetic-demo"}


@app.post("/v1/score")
def score(request: TransactionRequest) -> dict[str, Any]:
    try:
        return service.assess(Transaction.from_dict(request.model_dump())).to_dict()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
