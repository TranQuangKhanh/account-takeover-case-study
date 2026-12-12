# Account takeover case study

Fraud analysis of three customers' card transactions, a comparison of two detection rules, and the design of an AI investigation agent.

## Where to look

- **`report.md`** (also `report.pdf`): the write-up with my answers to Parts 1, 2 and 3, the agent flow diagram, my assumptions, and how I used AI tools.
- **Part 1** (read the evidence): `src/data_quality.py`, `src/travel_speed.py`, `sql/devices_used_by_multiple_customers.sql`, run with `src/run_part1.py`. Saved output: `output/part1_results.txt`.
- **Part 2** (detection rules): the new signal is `src/shared_device_signal.py`, the rule numbers are in `src/rule_metrics.py`, run with `src/run_part2.py`. Saved output: `output/part2_results.txt`.
- **Part 3** (AI agent): design only, so there is no code. It is in `report.md`.

## How to run

Python 3.8 or newer. The code uses only the standard library, so there is nothing to install. Run these from the repository root:

```
python -m unittest discover       # runs all 22 tests
python -m src.run_part1           # invalid values, distance and speed, shared devices (SQL)
python -m src.run_part2           # rule precision and recall, new shared-device signal
```

## Layout

```
data/       customers.csv, transactions.csv (copied from the case)
src/        data_quality.py        checks coordinates, IP, device id, time and amount
            travel_speed.py        distance (haversine) and implied speed per customer
            shared_device_signal.py  Part 2 signal
            rule_metrics.py        precision, recall, review capacity
            run_part1.py, run_part2.py
sql/        devices_used_by_multiple_customers.sql   (SQLite)
tests/      unit tests, including the data-quality checks
output/     saved results of the two runners
```

## Notes

- The two invalid values in the data (the latitude of transaction 7 and the IP of transaction 9) are kept on purpose. The code reports them and does not repair them.
- All times are GMT+7, and a speed above 900 km/h is treated as impossible. The other assumptions are at the top of each part of `report.md`.
- The SQL query runs in an in-memory SQLite database created by `src/run_part1.py`.
- There are no API keys or secrets in this repository.
