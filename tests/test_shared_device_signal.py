import unittest
from datetime import datetime

from src.shared_device_signal import shared_device_flags


def tx(i, customer, device, hour):
    return {"id": i, "customer": customer, "device": device,
            "time": datetime(2026, 1, 1, hour, 0)}


class SharedDeviceTests(unittest.TestCase):
    def test_second_customer_on_same_device_is_flagged(self):
        rows = [tx(1, "Thao", "D1", 9), tx(2, "Lan", "D1", 10)]
        self.assertEqual(shared_device_flags(rows), {2: ["Thao"]})

    def test_first_customer_is_not_flagged(self):
        rows = [tx(1, "Thao", "D1", 9), tx(2, "Lan", "D1", 10)]
        self.assertNotIn(1, shared_device_flags(rows))

    def test_same_customer_on_own_device_is_not_flagged(self):
        rows = [tx(1, "Thao", "D1", 9), tx(2, "Thao", "D1", 10)]
        self.assertEqual(shared_device_flags(rows), {})

    def test_input_order_does_not_matter(self):
        rows = [tx(2, "Lan", "D1", 10), tx(1, "Thao", "D1", 9)]
        self.assertEqual(shared_device_flags(rows), {2: ["Thao"]})

    def test_different_devices_are_not_flagged(self):
        rows = [tx(1, "Thao", "D1", 9), tx(2, "Lan", "D2", 10)]
        self.assertEqual(shared_device_flags(rows), {})
