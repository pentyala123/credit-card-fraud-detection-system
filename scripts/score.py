#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from fraud_detection.models import Transaction
from fraud_detection.service import FraudDetectionService


parser = argparse.ArgumentParser(description="Score one synthetic transaction")
parser.add_argument("input", nargs="?", default="data/synthetic/sample_transaction.json")
parser.add_argument("--model")
args = parser.parse_args()
payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
result = FraudDetectionService(args.model).assess(Transaction.from_dict(payload))
print(json.dumps(result.to_dict(), indent=2))
