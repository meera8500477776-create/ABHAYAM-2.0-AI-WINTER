import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import create_app

class AuthTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.client=TestClient(create_app(str(Path(tmp.name)/"test.sqlite")))
        self.client.__enter__();self.addCleanup(self.client.__exit__,None,None,None)
        self.data={"username":"winterguest","password":"long-demo-password"}
    def test_session(self):
        self.assertEqual(self.client.post("/api/auth/register",json=self.data).status_code,201)
        token=self.client.post("/api/auth/login",json=self.data).json()["access_token"]
        h={"Authorization":"Bearer "+token}
        self.assertEqual(self.client.get("/api/auth/me",headers=h).json()["role"],"attendee")
        self.assertEqual(self.client.post("/api/auth/logout",headers=h).status_code,200)
        self.assertEqual(self.client.get("/api/auth/me",headers=h).status_code,401)
    def test_duplicate(self):
        self.client.post("/api/auth/register",json=self.data)
        self.assertEqual(self.client.post("/api/auth/register",json=self.data).status_code,409)
    def test_no_session(self):
        self.assertEqual(self.client.get("/api/auth/me").status_code,401)
    def test_wrong_password(self):
        self.client.post("/api/auth/register",json=self.data)
        self.assertEqual(self.client.post("/api/auth/login",json={**self.data,"password":"wrong-password"}).status_code,401)
    def test_role_escalation(self):
        response=self.client.post("/api/auth/register",json={**self.data,"role":"organiser"})
        self.assertEqual(response.json()["role"],"attendee")
