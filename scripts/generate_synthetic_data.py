#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


FIELDS = [
    "transaction_id", "amount", "timestamp", "merchant_category", "country",
    "card_present", "distance_from_home_km", "transactions_last_hour",
    "average_amount_30d", "declined_last_24h", "synthetic", "is_fraud",
]


def generate_row(index: int, rng: random.Random) -> dict[str, object]:
    fraud = rng.random() < 0.06
    baseline = round(rng.uniform(20, 180), 2)
    if fraud:
        amount = round(baseline * rng.uniform(4, 15), 2)
        category = rng.choice(["crypto", "wire_transfer", "gift_cards", "online_gambling"])
        country = rng.choice(["GB", "BR", "SG", "NG"])
        present = False
        distance = round(rng.uniform(500, 9000), 1)
        velocity = rng.randint(4, 12)
        declines = rng.randint(1, 6)
        hour = rng.choice([0, 1, 2, 3, 4, 13, 18])
    else:
        amount = round(max(1, rng.gauss(baseline, baseline * 0.45)), 2)
        category = rng.choice(["grocery", "fuel", "restaurant", "retail", "utilities"])
        country = "US" if rng.random() < 0.96 else rng.choice(["CA", "MX"])
        present = rng.random() < 0.75
        distance = round(max(0, rng.gauss(25, 40)), 1)
        velocity = rng.randint(0, 3)
        declines = rng.choices([0, 1, 2], weights=[90, 9, 1])[0]
        hour = rng.randint(6, 23)
    timestamp = datetime(2026, 1, 1, hour, tzinfo=timezone.utc) + timedelta(days=index % 180)
    return {
        "transaction_id": f"SYNTH-TXN-{index:06d}",
        "amount": amount,
        "timestamp": timestamp.isoformat(),
        "merchant_category": category,
        "country": country,
        "card_present": str(present).lower(),
        "distance_from_home_km": distance,
        "transactions_last_hour": velocity,
        "average_amount_30d": baseline,
        "declined_last_24h": declines,
        "synthetic": "true",
        "is_fraud": int(fraud),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate fictional transaction data")
    parser.add_argument("--rows", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default="data/synthetic/transactions.csv")
    args = parser.parse_args()
    if args.rows < 100:
        raise SystemExit("Generate at least 100 rows for the demonstration split")
    destination = Path(args.output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)
    with destination.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(generate_row(index, rng) for index in range(args.rows))
    print(f"Wrote {args.rows} synthetic rows to {destination}")


if __name__ == "__main__":
    main()
