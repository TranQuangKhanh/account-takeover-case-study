"""Distance and implied speed between a customer's consecutive transactions."""
import math
from collections import defaultdict

EARTH_RADIUS_KM = 6371.0088
# About the cruising speed of a passenger jet. Anything faster between two
# purchases cannot be one person physically moving between the two places.
MAX_PLAUSIBLE_KMH = 900


def haversine_km(lat1, lon1, lat2, lon2):
    """Great-circle distance in km between two latitude/longitude points."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = p2 - p1
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlam / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))


def add_travel_metrics(rows, max_kmh=MAX_PLAUSIBLE_KMH):
    """Add prev_id, distance_km, hours, speed_kmh and travel_flag to every row.

    "Previous" means the customer's latest earlier transaction WITH VALID
    COORDINATES. A row with bad coordinates is skipped, not trusted, and is
    never used as the reference point for the next row.
    """
    by_customer = defaultdict(list)
    for row in rows:
        by_customer[row["customer"]].append(row)

    for txs in by_customer.values():
        txs.sort(key=lambda r: r["time"])
        prev = None
        for row in txs:
            row.update(prev_id=None, distance_km=None, hours=None,
                       speed_kmh=None, travel_flag="")
            if not row["coord_ok"]:
                row["travel_flag"] = "SKIPPED (invalid coordinates)"
                continue
            if prev is None:
                row["travel_flag"] = "first valid transaction"
            else:
                dist = haversine_km(prev["lat"], prev["lon"], row["lat"], row["lon"])
                hours = (row["time"] - prev["time"]).total_seconds() / 3600
                if hours > 0:
                    speed = dist / hours
                else:
                    speed = 0.0 if dist == 0 else math.inf
                row.update(prev_id=prev["id"], distance_km=dist, hours=hours,
                           speed_kmh=speed,
                           travel_flag="IMPOSSIBLE" if speed > max_kmh else "ok")
            prev = row
    return rows
