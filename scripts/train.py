#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from fraud_detection.evaluation import select_threshold
from fraud_detection.features import FEATURE_NAMES, build_features, feature_vector
from fraud_detection.models import Transaction


def main() -> None:
    parser = argparse.ArgumentParser(description="Train a synthetic fraud-detection baseline")
    parser.add_argument("--data", default="data/synthetic/transactions.csv")
    parser.add_argument("--model", choices=["random_forest", "xgboost"], default="random_forest")
    parser.add_argument("--output", default="models/fraud_pipeline.joblib")
    parser.add_argument("--minimum-recall", type=float, default=0.80)
    args = parser.parse_args()
    try:
        import joblib
        from sklearn.ensemble import IsolationForest, RandomForestClassifier
        from sklearn.metrics import average_precision_score, roc_auc_score
        from sklearn.model_selection import train_test_split
    except ImportError as exc:
        raise SystemExit("Training requires: pip install -e '.[ml]'") from exc

    with Path(args.data).open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    transactions = [
        Transaction.from_dict({**row, "card_present": row["card_present"].lower() == "true", "synthetic": True})
        for row in rows
    ]
    x = [feature_vector(build_features(item)) for item in transactions]
    y = [int(row["is_fraud"]) for row in rows]
    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.25, random_state=42, stratify=y
    )
    if args.model == "xgboost":
        try:
            from xgboost import XGBClassifier
        except ImportError as exc:
            raise SystemExit("XGBoost requires: pip install -e '.[xgboost]'") from exc
        classifier = XGBClassifier(
            n_estimators=250, max_depth=5, learning_rate=0.05, subsample=0.8,
            colsample_bytree=0.8, eval_metric="logloss", random_state=42,
        )
    else:
        classifier = RandomForestClassifier(
            n_estimators=300, max_depth=10, class_weight="balanced", random_state=42, n_jobs=-1
        )
    classifier.fit(x_train, y_train)
    legitimate_train = [row for row, label in zip(x_train, y_train) if label == 0]
    anomaly = IsolationForest(n_estimators=200, contamination=0.06, random_state=42, n_jobs=-1)
    anomaly.fit(legitimate_train)
    classifier_scores = classifier.predict_proba(x_test)[:, 1]
    anomaly_scores = [-float(item) for item in anomaly.decision_function(x_test)]
    normalized_anomaly = [max(0.0, min(1.0, item + 0.5)) for item in anomaly_scores]
    combined = [0.85 * float(a) + 0.15 * b for a, b in zip(classifier_scores, normalized_anomaly)]
    threshold_metrics = select_threshold(y_test, combined, minimum_recall=args.minimum_recall)
    destination = Path(args.output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    artifact = {
        "classifier": classifier,
        "anomaly_detector": anomaly,
        "threshold": threshold_metrics["threshold"],
        "feature_names": FEATURE_NAMES,
        "model_version": f"{args.model}-synthetic-v1",
    }
    joblib.dump(artifact, destination)
    report = {
        "warning": "Synthetic demonstration metrics only; not production performance",
        "rows": len(rows),
        "fraud_rate": round(sum(y) / len(y), 4),
        "model": args.model,
        "roc_auc": round(roc_auc_score(y_test, combined), 4),
        "average_precision": round(average_precision_score(y_test, combined), 4),
        "operating_point": threshold_metrics,
        "artifact": str(destination),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
