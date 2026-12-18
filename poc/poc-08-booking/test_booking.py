import tempfile
import unittest
from pathlib import Path
from booking import Booking
class BookingTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.path=str(Path(tmp.name)/"test.sqlite");self.db=Booking(self.path)
    def test_inventory(self):
        self.assertEqual(len(self.db.seats()),48)
    def test_price_and_persistence(self):
        t=self.db.book("A1");self.assertEqual(t["price_inr"],999)
        self.assertEqual(Booking(self.path).verify(t["token"])["seat"],"A1")
    def test_duplicate(self):
        self.db.book("A1")
        with self.assertRaises(ValueError):self.db.book("A1")
    def test_invalid(self):
        with self.assertRaises(ValueError):self.db.book("Z9")
        self.assertIsNone(self.db.verify("invalid"))
    def test_redeem_once(self):
        t=self.db.book("F1");self.assertTrue(self.db.redeem(t["token"]))
        self.assertFalse(self.db.redeem(t["token"]))
