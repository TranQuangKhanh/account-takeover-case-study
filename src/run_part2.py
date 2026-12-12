"""Part 2 runner.   Run from the repository root:   python -m src.run_part2"""
from pathlib import Path

from src.data_quality import load_transactions
from src.rule_metrics import (DAILY_FRAUD, DAILY_REVIEWS, fraud_found_when_reviewing,
                              precision, recall)
from src.shared_device_signal import shared_device_flags

ROOT = Path(__file__).resolve().parent.parent
RULES = {"A": (1500, 150), "B": (250, 90)}


def main():
    print(f"=== Rules (about {DAILY_FRAUD} fraud/day, {DAILY_REVIEWS} reviews/day) ===")
    print(f"{'rule':<5}{'flagged':>8}{'fraud':>7}{'precision':>11}{'recall':>8}"
          f"{'fraud found with 300 reviews':>32}")
    for name, (flagged, fraud) in RULES.items():
        found = fraud_found_when_reviewing(flagged, fraud)
        print(f"{name:<5}{flagged:>8}{fraud:>7}{precision(fraud, flagged):>11.0%}"
              f"{recall(fraud):>8.0%}{found:>32.0f}")

    print("\n=== New signal: device already used by another customer ===")
    rows = load_transactions(ROOT / "data" / "transactions.csv")
    flagged = shared_device_flags(rows)
    for tx_id, others in sorted(flagged.items()):
        r = next(x for x in rows if x["id"] == tx_id)
        print(f"#{tx_id:<3}{r['customer']:<6}device {r['device']} was used before by {', '.join(others)}")


if __name__ == "__main__":
    main()
