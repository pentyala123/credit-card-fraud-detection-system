from __future__ import annotations


def confusion_counts(labels: list[int], scores: list[float], threshold: float) -> dict[str, int]:
    predictions = [int(score >= threshold) for score in scores]
    return {
        "true_positives": sum(y == 1 and p == 1 for y, p in zip(labels, predictions)),
        "false_positives": sum(y == 0 and p == 1 for y, p in zip(labels, predictions)),
        "true_negatives": sum(y == 0 and p == 0 for y, p in zip(labels, predictions)),
        "false_negatives": sum(y == 1 and p == 0 for y, p in zip(labels, predictions)),
    }


def metrics_at_threshold(labels: list[int], scores: list[float], threshold: float) -> dict[str, float | int]:
    counts = confusion_counts(labels, scores, threshold)
    tp, fp = counts["true_positives"], counts["false_positives"]
    tn, fn = counts["true_negatives"], counts["false_negatives"]
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    false_positive_rate = fp / (fp + tn) if fp + tn else 0.0
    return {
        **counts,
        "threshold": threshold,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "false_positive_rate": round(false_positive_rate, 4),
    }


def select_threshold(labels: list[int], scores: list[float], *, minimum_recall: float = 0.80) -> dict[str, float | int]:
    """Choose the lowest-FP threshold among candidates meeting the recall target."""

    candidates = [metrics_at_threshold(labels, scores, step / 100) for step in range(5, 100, 5)]
    eligible = [item for item in candidates if item["recall"] >= minimum_recall]
    if not eligible:
        return max(candidates, key=lambda item: (item["recall"], -item["false_positive_rate"]))
    return min(eligible, key=lambda item: (item["false_positive_rate"], -item["precision"], -item["threshold"]))
