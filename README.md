<div align="center">

# Credit Card Fraud Detection System

### Classification • Anomaly detection • False-positive-aware thresholding

**Public-safe machine-learning portfolio implementation using generated transactions**

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![Models](https://img.shields.io/badge/Models-Random_Forest_%7C_XGBoost_%7C_Isolation_Forest-orange)](#modeling-pipeline)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![CI](https://github.com/pentyala123/credit-card-fraud-detection-system/actions/workflows/ci.yml/badge.svg)](https://github.com/pentyala123/credit-card-fraud-detection-system/actions/workflows/ci.yml)

</div>

## Overview

This repository demonstrates a fraud-detection workflow for large transaction datasets. It combines engineered behavioral features, supervised classification with Random Forest or XGBoost, an Isolation Forest anomaly signal, and operating-threshold selection designed to reduce false positives while maintaining a configurable recall target.

The repository is independently written for public demonstration. It uses generated transactions only and contains no real cardholder data, payment credentials, bank rules, employer/client code, production models, or confidential information.

> Synthetic metrics are software demonstrations—not evidence of real-world fraud performance. Do not use this system for financial decisions.

## Features

- Deterministic generator for thousands of synthetic transactions
- Behavioral and velocity feature engineering
- Class-balanced Random Forest baseline
- Optional XGBoost classifier
- Isolation Forest trained on synthetic legitimate transactions
- Blended supervised and anomaly risk score
- Threshold search minimizing false-positive rate subject to minimum recall
- Precision, recall, ROC AUC, average precision, and confusion counts
- Transparent fallback scorer when no model artifact is configured
- FastAPI scoring endpoint and Streamlit dashboard
- Unit tests, Docker Compose, and GitHub Actions CI

## Modeling pipeline

```mermaid
flowchart LR
    A[Generated transactions] --> B[Behavioral features]
    B --> C[Random Forest or XGBoost]
    B --> D[Isolation Forest]
    C --> E[85% classifier score]
    D --> F[15% anomaly score]
    E --> G[Blended risk score]
    F --> G
    G --> H[Recall-constrained threshold]
    H --> I[Approve or manual review]
```

## Engineered features

- Transaction amount and amount-to-30-day-average ratio
- Card-present indicator
- Distance from synthetic home location
- Transactions during the previous hour
- Declines during the previous 24 hours
- Unusual-hour indicator
- Higher-risk merchant-category indicator
- Cross-border indicator

## Quick start

```bash
git clone https://github.com/pentyala123/credit-card-fraud-detection-system.git
cd credit-card-fraud-detection-system
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[api,ui,ml]"
```

Score the included synthetic example with the transparent fallback:

```bash
PYTHONPATH=src python scripts/score.py
```

## Generate training data

```bash
python scripts/generate_synthetic_data.py \
  --rows 5000 \
  --seed 42 \
  --output data/synthetic/transactions.csv
```

The generated CSV is ignored by Git because it is reproducible.

## Train the models

Random Forest plus Isolation Forest:

```bash
PYTHONPATH=src python scripts/train.py \
  --model random_forest \
  --minimum-recall 0.80 \
  --output models/fraud_pipeline.joblib
```

Optional XGBoost plus Isolation Forest:

```bash
python -m pip install -e ".[xgboost]"
PYTHONPATH=src python scripts/train.py --model xgboost
```

Generated model artifacts are ignored by Git. The training report clearly labels every metric as synthetic.

## Run the application

```bash
export FRAUD_MODEL_PATH=models/fraud_pipeline.joblib  # optional
uvicorn fraud_detection.api:app --reload --port 8000
```

In a second terminal:

```bash
streamlit run src/fraud_detection/ui.py
```

- API documentation: `http://localhost:8000/docs`
- Dashboard: `http://localhost:8501`

## API example

```bash
curl -X POST http://localhost:8000/v1/score \
  -H "Content-Type: application/json" \
  --data @data/synthetic/sample_transaction.json
```

Example response:

```json
{
  "transaction_id": "SYNTH-TXN-DEMO-001",
  "risk_score": 1.0,
  "decision": "manual_review",
  "reasons": [
    "amount is much higher than the 30-day baseline",
    "transaction is card-not-present",
    "transaction is far from the synthetic home location",
    "high transaction velocity",
    "recent declined attempts",
    "unusual transaction hour",
    "higher-risk merchant category",
    "cross-border transaction"
  ],
  "model_version": "transparent-fallback-v1"
}
```

## False-positive strategy

Fraud datasets are imbalanced, so accuracy alone is misleading. The training workflow:

1. Uses a stratified holdout split.
2. Reports ranking metrics and operating-point metrics.
3. Searches thresholds from 0.05 through 0.95.
4. Keeps thresholds meeting the configured minimum recall.
5. Selects the eligible threshold with the lowest false-positive rate.

Real deployment would require monetary cost analysis, calibration, temporal validation, delayed-label handling, segment-level fairness checks, and human case-review capacity planning.

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Docker

```bash
docker compose up --build
```

## Structure

```text
├── data/synthetic/sample_transaction.json
├── docs/architecture.md
├── docs/model-card.md
├── models/.gitkeep
├── scripts/
│   ├── generate_synthetic_data.py
│   ├── score.py
│   └── train.py
├── src/fraud_detection/
│   ├── api.py
│   ├── evaluation.py
│   ├── features.py
│   ├── models.py
│   ├── scoring.py
│   ├── service.py
│   └── ui.py
├── tests/
├── Dockerfile
└── docker-compose.yml
```

## Production limitations

- Never upload cardholder data, account numbers, transaction exports, credentials, or internal fraud rules.
- Synthetic results must not be presented as production performance.
- The demo does not establish PCI DSS compliance.
- Production scoring requires secure streaming infrastructure, point-in-time features, a model registry, monitoring, drift detection, explainability, audit logs, and human review.

Read the [architecture](docs/architecture.md), [model card](docs/model-card.md), and [security policy](SECURITY.md).

## Author

**Meghana Pentyala** — Generative AI Engineer | AI/ML | Agentic AI | AWS & Azure

- [GitHub](https://github.com/pentyala123)
- [LinkedIn](https://www.linkedin.com/in/meghana-pentyala-00a146198)
- [Portfolio](https://pentyala123.github.io/MeghanaPentyala/)

## License

[MIT](LICENSE)
