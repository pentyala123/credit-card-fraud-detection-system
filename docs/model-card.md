# Fraud Model Card

## Intended use

Educational classification, anomaly-detection, and threshold-evaluation workflow on generated transactions.

## Models

- Random Forest baseline with class balancing
- Optional XGBoost classifier
- Isolation Forest trained on synthetic legitimate transactions
- Weighted score: 85% classifier and 15% anomaly signal

## Evaluation

The training script reports ROC AUC, average precision, precision, recall, confusion counts, and false-positive rate. Threshold selection minimizes false positives subject to a minimum recall target.

## Limitations

Synthetic metrics do not represent real fraud performance. The generated data is intentionally learnable and lacks real-world drift, adversarial adaptation, delayed labels, network relationships, merchant diversity, and operational costs. Do not use this artifact for financial decisions or claim its results as production performance.
