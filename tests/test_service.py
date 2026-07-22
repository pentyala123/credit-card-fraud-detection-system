import unittest

from fraud_detection.models import Transaction
from fraud_detection.service import FraudDetectionService


def transaction(*, synthetic=True, amount=900, average=60):
    return Transaction.from_dict(
        {
            "transaction_id": "SYNTH-1", "amount": amount,
            "timestamp": "2026-01-01T02:00:00Z", "merchant_category": "crypto",
            "country": "GB", "card_present": False, "distance_from_home_km": 1500,
            "transactions_last_hour": 7, "average_amount_30d": average,
            "declined_last_24h": 3, "synthetic": synthetic,
        }
    )


class ServiceTests(unittest.TestCase):
    def test_high_risk_synthetic_transaction_is_reviewed(self):
        result = FraudDetectionService().assess(transaction())
        self.assertEqual(result.decision, "manual_review")
        self.assertGreaterEqual(result.risk_score, 0.65)

    def test_real_transaction_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "synthetic transactions only"):
            FraudDetectionService().assess(transaction(synthetic=False))


if __name__ == "__main__":
    unittest.main()
