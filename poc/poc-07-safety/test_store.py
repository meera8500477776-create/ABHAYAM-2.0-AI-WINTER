import tempfile
import unittest
from pathlib import Path
from store import Store
class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=str(Path(self.tmp.name)/"test.sqlite")
        self.store=Store(self.path)
    def test_persistence(self):
        item=self.store.create("Demo announcement")
        self.assertEqual(Store(self.path).list(),[item])
    def test_ack(self):
        item=self.store.create("Demo alert")
        self.store.ack(item["id"],"demo-attendee")
        self.store.ack(item["id"],"demo-attendee")
    def test_unknown(self):
        with self.assertRaises(KeyError): self.store.ack(99,"demo")
    def test_blank(self):
        with self.assertRaises(ValueError): self.store.create(" ")
