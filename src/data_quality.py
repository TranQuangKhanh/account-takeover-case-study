"""Data-quality checks for the transactions table.

Rule of this module: report problems, never silently repair them.
A bad value is flagged so that the analysis can decide whether to trust it.
"""
import csv
import re
from datetime import datetime

MAC_RE = re.compile(r"^([0-9A-F]{2}:){5}[0-9A-F]{2}$")
UUID_RE = re.compile(r"^[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}$")
TIME_FORMAT = "%Y-%m-%d %H:%M"  # all times in the file are GMT+7


def normalize_device(device_id):
    """Upper-case and trim so the same device is never counted twice."""
    return device_id.strip().upper()


def check_coordinates(lat, lon):
    issues = []
    if lat is None:
        issues.append("latitude is not a number")
    elif not -90 <= lat <= 90:
        issues.append(f"latitude {lat} outside [-90, 90]")
    if lon is None:
        issues.append("longitude is not a number")
    elif not -180 <= lon <= 180:
        issues.append(f"longitude {lon} outside [-180, 180]")
    return issues


def check_ip(ip):
    parts = ip.strip().split(".")
    if len(parts) != 4 or not all(p.isdigit() for p in parts):
        return [f"IP {ip!r} is not a dotted quad"]
    too_big = [p for p in parts if int(p) > 255]
    if too_big:
        return [f"IP {ip} has octet(s) above 255: {', '.join(too_big)}"]
    return []


def check_device(device_id):
    device = normalize_device(device_id)
    if MAC_RE.match(device) or UUID_RE.match(device):
        return []
    return [f"device id {device_id!r} is neither MAC nor UUID format"]


def _to_float(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def build_row(raw):
    """Turn one raw CSV row (all strings) into typed fields plus a list of issues."""
    lat, lon = _to_float(raw["latitude"]), _to_float(raw["longitude"])
    coord_issues = check_coordinates(lat, lon)
    issues = list(coord_issues)
    issues += check_ip(raw["ip_address"])
    issues += check_device(raw["device_id"])

    try:
        when = datetime.strptime(raw["time_gmt7"], TIME_FORMAT)
    except ValueError:
        when = None
        issues.append(f"time {raw['time_gmt7']!r} cannot be parsed")

    try:
        amount = int(raw["amount_vnd"])
        if amount <= 0:
            issues.append(f"amount {amount} is not positive")
    except ValueError:
        amount = None
        issues.append(f"amount {raw['amount_vnd']!r} is not an integer")

    return {
        "id": int(raw["transaction_id"]),
        "customer": raw["customer"],
        "time": when,
        "amount": amount,
        "vendor": raw["vendor"],
        "lat": lat,
        "lon": lon,
        "ip": raw["ip_address"].strip(),
        "device": normalize_device(raw["device_id"]),
        "issues": issues,
        # True only if both coordinates are numbers inside their valid range.
        "coord_ok": not coord_issues,
    }


def load_transactions(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [build_row(raw) for raw in csv.DictReader(f)]
