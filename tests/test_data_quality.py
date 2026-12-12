import unittest
from pathlib import Path

from src.data_quality import (build_row, check_coordinates, check_device, check_ip,
                         load_transactions)

DATA = Path(__file__).resolve().parent.parent / "data" / "transactions.csv"


class CoordinateChecks(unittest.TestCase):
    def test_latitude_below_minus_90_is_flagged(self):
        # transaction #7 in the case
        self.assertTrue(check_coordinates(-92.253425, -12.568422))

    def test_valid_coordinates_pass(self):
        self.assertEqual(check_coordinates(10.7721095, 106.6982784), [])

    def test_longitude_out_of_range_is_flagged(self):
        self.assertTrue(check_coordinates(10.0, 181.0))


class IpChecks(unittest.TestCase):
    def test_octet_above_255_is_flagged(self):
        # transaction #9 in the case
        self.assertTrue(check_ip("156.33.341.9"))

    def test_valid_ip_passes(self):
        self.assertEqual(check_ip("118.69.35.205"), [])

    def test_wrong_number_of_octets_is_flagged(self):
        self.assertTrue(check_ip("118.69.35"))


class DeviceChecks(unittest.TestCase):
    def test_mac_and_uuid_formats_pass(self):
        self.assertEqual(check_device("F4:5C:89:A3:03:A7"), [])
        self.assertEqual(check_device("E892B60A-05EB-4F56-9C1D-AE6C08FF1E55"), [])

    def test_lowercase_is_normalised_not_flagged(self):
        self.assertEqual(check_device("f4:5c:89:a3:03:a7"), [])

    def test_garbage_is_flagged(self):
        self.assertTrue(check_device("not-a-device"))


class WholeDataset(unittest.TestCase):
    def test_only_transactions_7_and_9_have_issues(self):
        rows = load_transactions(DATA)
        self.assertEqual(len(rows), 21)
        flagged = {r["id"] for r in rows if r["issues"]}
        self.assertEqual(flagged, {7, 9})

    def test_bad_coordinates_make_row_unusable_for_distance(self):
        raw = {"transaction_id": "7", "customer": "Thao", "time_gmt7": "2020-09-18 23:40",
               "amount_vnd": "3500000", "vendor": "Chanel", "latitude": "-92.253425",
               "longitude": "-12.568422", "ip_address": "98.139.212.180",
               "device_id": "86310E68-9C9A-437E-9EA7-58CCD3DEB168"}
        self.assertFalse(build_row(raw)["coord_ok"])


if __name__ == "__main__":
    unittest.main()
