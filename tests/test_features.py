import unittest

from fraud_detection.features import build_features
from fraud_detection.models import Transaction


class FeatureTests(unittest.TestCase):
    def test_transaction_features(self):
        transaction = Transaction.from_dict(
            {
                "transaction_id": "S1", "amount": 500, "timestamp": "2026-01-01T02:00:00Z",
                "merchant_category": "crypto", "country": "GB", "card_present": False,
                "distance_from_home_km": 1000, "transactions_last_hour": 6,
                "average_amount_30d": 50, "declined_last_24h": 2, "synthetic": True,
            }
        )
        features = build_features(transaction)
        self.assertEqual(features["amount_ratio_30d"], 10)
        self.assertEqual(features["unusual_hour"], 1)
        self.assertEqual(features["cross_border"], 1)
        self.assertEqual(features["high_risk_merchant"], 1)


if __name__ == "__main__":
    unittest.main()
