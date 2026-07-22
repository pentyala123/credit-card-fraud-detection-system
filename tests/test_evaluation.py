import unittest

from fraud_detection.evaluation import metrics_at_threshold, select_threshold


class EvaluationTests(unittest.TestCase):
    def test_confusion_metrics(self):
        result = metrics_at_threshold([0, 0, 1, 1], [0.1, 0.6, 0.7, 0.9], 0.65)
        self.assertEqual(result["true_positives"], 2)
        self.assertEqual(result["false_positives"], 0)
        self.assertEqual(result["recall"], 1.0)

    def test_threshold_selection_honors_recall(self):
        result = select_threshold([0, 0, 1, 1], [0.1, 0.4, 0.7, 0.9], minimum_recall=1.0)
        self.assertGreaterEqual(result["recall"], 1.0)
        self.assertEqual(result["false_positives"], 0)


if __name__ == "__main__":
    unittest.main()
