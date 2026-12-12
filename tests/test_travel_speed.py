import unittest
from datetime import datetime

from src.travel_speed import add_travel_metrics, haversine_km


def tx(i, customer, when, lat, lon, ok=True):
    return {"id": i, "customer": customer, "time": datetime.strptime(when, "%Y-%m-%d %H:%M"),
            "lat": lat, "lon": lon, "coord_ok": ok}


class Haversine(unittest.TestCase):
    def test_same_point_is_zero(self):
        self.assertEqual(haversine_km(10.0, 106.0, 10.0, 106.0), 0)

    def test_ho_chi_minh_city_to_hanoi_is_about_1150_km(self):
        d = haversine_km(10.7769, 106.7009, 21.0285, 105.8542)
        self.assertTrue(1100 < d < 1200, d)


class TravelMetrics(unittest.TestCase):
    def test_impossible_speed_is_flagged(self):
        rows = [tx(1, "A", "2020-01-01 00:00", 10.77, 106.70),
                tx(2, "A", "2020-01-01 08:00", 38.90, -77.04)]   # ~13,000 km in 8 h
        add_travel_metrics(rows)
        self.assertEqual(rows[1]["travel_flag"], "IMPOSSIBLE")

    def test_plausible_trip_is_ok(self):
        rows = [tx(1, "A", "2020-01-01 00:00", 10.77, 106.70),
                tx(2, "A", "2020-01-02 12:00", 38.90, -77.04)]   # 36 h
        add_travel_metrics(rows)
        self.assertEqual(rows[1]["travel_flag"], "ok")

    def test_invalid_coordinates_are_skipped_and_not_used_as_previous(self):
        rows = [tx(1, "A", "2020-01-01 00:00", 10.77, 106.70),
                tx(2, "A", "2020-01-02 00:00", -92.0, 10.0, ok=False),
                tx(3, "A", "2020-01-03 00:00", 10.77, 106.70)]
        add_travel_metrics(rows)
        self.assertTrue(rows[1]["travel_flag"].startswith("SKIPPED"))
        self.assertEqual(rows[2]["prev_id"], 1)

    def test_customers_are_not_mixed(self):
        rows = [tx(1, "A", "2020-01-01 00:00", 10.77, 106.70),
                tx(2, "B", "2020-01-01 01:00", 38.90, -77.04)]
        add_travel_metrics(rows)
        self.assertIsNone(rows[1]["prev_id"])


if __name__ == "__main__":
    unittest.main()
