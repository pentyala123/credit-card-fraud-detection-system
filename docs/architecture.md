# Architecture

```mermaid
flowchart LR
    A[Synthetic transactions] --> B[Validation and feature engineering]
    B --> C[Random Forest or XGBoost]
    B --> D[Isolation Forest]
    C --> E[Blended risk score]
    D --> E
    E --> F[Recall-constrained threshold]
    F --> G[Approve or manual review]
    G --> H[FastAPI and Streamlit]
```

The classifier learns labeled fraud patterns while Isolation Forest contributes an anomaly signal. Threshold selection searches for the lowest false-positive rate among operating points meeting a configurable recall target. The committed API uses transparent fallback scoring until a trained artifact is supplied.

A production implementation needs streaming features, point-in-time correctness, idempotency, model registry, drift monitoring, delayed-label handling, calibrated scores, champion/challenger deployment, explainability, case management, human review, and secure payment-data controls.
