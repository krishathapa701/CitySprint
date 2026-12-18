import sys
import types
import unittest

# The fare and booking-code tests do not need a running MySQL server.
# Stub the db module so the services module can be imported in a clean Python environment.
fake_db = types.ModuleType("db")
fake_db.fetch_one = lambda *a, **k: None
fake_db.fetch_all = lambda *a, **k: []
fake_db.execute = lambda *a, **k: 1
fake_db.transaction = lambda callback: None
sys.modules["db"] = fake_db

from security import hash_password, verify_password
from services import estimate_fare, make_booking_code

class SecurityTests(unittest.TestCase):
    def test_hash_and_verify(self):
        encoded = hash_password("CitySprint#2026")
        self.assertNotEqual(encoded, "CitySprint#2026")
        self.assertTrue(verify_password("CitySprint#2026", encoded))
        self.assertFalse(verify_password("wrong-password", encoded))

    def test_short_password_rejected(self):
        with self.assertRaises(ValueError):
            hash_password("short")

class ServicePureFunctionTests(unittest.TestCase):
    def test_vehicle_fares(self):
        self.assertEqual(estimate_fare("Mini"), 350.0)
        self.assertEqual(estimate_fare("Sedan"), 500.0)
        self.assertEqual(estimate_fare("SUV"), 850.0)
        self.assertEqual(estimate_fare("Premium"), 1200.0)

    def test_booking_code_shape(self):
        code = make_booking_code()
        self.assertTrue(code.startswith("CS-"))
        self.assertEqual(len(code), 11)

if __name__ == "__main__":
    unittest.main()
