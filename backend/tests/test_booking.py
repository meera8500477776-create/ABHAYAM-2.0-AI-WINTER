import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import create_app
class BookingTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.c=TestClient(create_app(str(Path(tmp.name)/"test.sqlite")))
        self.c.__enter__();self.addCleanup(self.c.__exit__,None,None,None)
        data={"username":"guest","password":"long-demo-password"}
        self.c.post("/api/auth/register",json=data)
        self.h={"Authorization":"Bearer "+self.c.post("/api/auth/login",json=data).json()["access_token"]}
    def book(self): return self.c.post("/api/events/aurora/bookings",json={"seat_id":"A1"},headers=self.h)
    def test_inventory(self): self.assertEqual(len(self.c.get("/api/events/aurora/seats").json()),48)
    def test_booking(self):
        t=self.book();self.assertEqual(t.status_code,201);self.assertEqual(t.json()["price_inr"],999)
        self.assertTrue(t.json()["qr_png_base64"])
        self.assertEqual(self.book().status_code,409)
        self.assertEqual(len(self.c.get("/api/bookings",headers=self.h).json()),1)
    def test_join_once(self):
        t=self.book().json()
        for status in (200,409):
            self.assertEqual(self.c.post("/api/events/aurora/join",json={"token":t["token"]},headers=self.h).status_code,status)
    def test_auth(self): self.assertEqual(self.c.post("/api/events/aurora/bookings",json={"seat_id":"A1"}).status_code,401)
