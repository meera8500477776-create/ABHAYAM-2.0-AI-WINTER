import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import create_app
from app.database import Database
from app.auth import create_user, Credentials
class AlertTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        path=str(Path(tmp.name)/"test.sqlite")
        self.c=TestClient(create_app(path));self.c.__enter__();self.addCleanup(self.c.__exit__,None,None,None)
        self.g={"username":"guest","password":"long-demo-password"}
        self.o={"username":"organiser","password":"long-demo-password"}
        self.c.post("/api/auth/register",json=self.g)
        create_user(Database(path),Credentials(**self.o),"organiser")
        self.gt=self.c.post("/api/auth/login",json=self.g).json()["access_token"]
        self.gh={"Authorization":"Bearer "+self.gt}
        self.oh={"Authorization":"Bearer "+self.c.post("/api/auth/login",json=self.o).json()["access_token"]}
        self.url="/api/events/aurora/alerts"
    def test_forbidden(self):
        self.assertEqual(self.c.post(self.url,json={"message":"Demo"},headers=self.gh).status_code,403)
        self.assertEqual(self.c.get(self.url,headers=self.gh).status_code,403)
    def test_delivery_ack(self):
        t=self.c.post("/api/events/aurora/bookings",json={"seat_id":"A1"},headers=self.gh).json()
        self.c.post("/api/events/aurora/join",json={"token":t["token"]},headers=self.gh)
        with self.c.websocket_connect("/ws/events/aurora") as ws:
            ws.send_text(self.gt);self.assertEqual(ws.receive_json()["type"],"history")
            a=self.c.post(self.url,json={"message":"Demo alert","kind":"safety"},headers=self.oh).json()
            self.assertEqual(ws.receive_json()["data"]["id"],a["id"])
            for _ in range(2): self.assertEqual(self.c.post(f"{self.url}/{a['id']}/ack",headers=self.gh).status_code,200)
            self.assertEqual(self.c.get(f"{self.url}/{a['id']}/acknowledgements",headers=self.oh).json()["count"],1)
