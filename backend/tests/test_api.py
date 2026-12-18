import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import create_app

class ApiTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.client=TestClient(create_app(str(Path(tmp.name)/"test.sqlite")))
        self.client.__enter__();self.addCleanup(self.client.__exit__,None,None,None)
    def test_health(self): self.assertEqual(self.client.get("/health").json()["status"],"ok")
    def test_ready(self): self.assertEqual(self.client.get("/ready").status_code,200)
    def test_events(self): self.assertEqual(self.client.get("/api/events").json()[0]["id"],"aurora")
    def test_detail(self): self.assertEqual(self.client.get("/api/events/aurora").status_code,200)
    def test_missing(self): self.assertEqual(self.client.get("/api/events/missing").status_code,404)
