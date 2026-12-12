"""Part 1 runner: data quality, travel speed, shared devices.

Run from the repository root:   python -m src.run_part1
"""
import csv
import sqlite3
from pathlib import Path

from src.data_quality import load_transactions
from src.travel_speed import MAX_PLAUSIBLE_KMH, add_travel_metrics

ROOT = Path(__file__).resolve().parent.parent
TRANSACTIONS = ROOT / "data" / "transactions.csv"
SHARED_DEVICES_SQL = ROOT / "sql" / "devices_used_by_multiple_customers.sql"


def section(title):
    print(f"\n=== {title} ===")


def report_quality(rows):
    section("1. Invalid values")
    flagged = [r for r in rows if r["issues"]]
    if not flagged:
        print("none")
    for r in flagged:
        for issue in r["issues"]:
            print(f"#{r['id']:<3} {r['customer']:<5} {issue}")


def report_travel(rows):
    section(f"2. Distance and implied speed from the previous valid transaction "
            f"(impossible > {MAX_PLAUSIBLE_KMH} km/h)")
    print(f"{'#':<4}{'cust':<6}{'prev':<6}{'km':>9}{'hours':>9}{'km/h':>9}  flag")
    for r in sorted(rows, key=lambda r: (r["customer"], r["time"])):
        prev = r["prev_id"] if r["prev_id"] is not None else "-"
        if r["distance_km"] is None:
            print(f"{r['id']:<4}{r['customer']:<6}{prev!s:<6}{'':>9}{'':>9}{'':>9}  {r['travel_flag']}")
        else:
            print(f"{r['id']:<4}{r['customer']:<6}{prev!s:<6}{r['distance_km']:>9.0f}"
                  f"{r['hours']:>9.1f}{r['speed_kmh']:>9.0f}  {r['travel_flag']}")


def report_shared_devices():
    section("3. Devices used by more than one customer (SQL)")
    db = sqlite3.connect(":memory:")
    db.execute("""CREATE TABLE transactions (
        transaction_id INTEGER, customer TEXT, time_gmt7 TEXT, amount_vnd INTEGER,
        vendor TEXT, latitude REAL, longitude REAL, ip_address TEXT, device_id TEXT)""")
    with open(TRANSACTIONS, newline="", encoding="utf-8") as f:
        db.executemany("INSERT INTO transactions VALUES (?,?,?,?,?,?,?,?,?)",
                       [tuple(r.values()) for r in csv.DictReader(f)])
    cursor = db.execute(SHARED_DEVICES_SQL.read_text(encoding="utf-8"))
    print(" | ".join(col[0] for col in cursor.description))
    for row in cursor:
        print(" | ".join(str(v) for v in row))


def main():
    rows = load_transactions(TRANSACTIONS)
    add_travel_metrics(rows)
    report_quality(rows)
    report_travel(rows)
    report_shared_devices()


if __name__ == "__main__":
    main()
