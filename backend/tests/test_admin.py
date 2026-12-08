import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from app.main import app
from app.database.session import SessionLocal, create_all_tables
from app.core.security import ensure_default_admin, hash_password
from app.models.entities import User


class TestAdminDashboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        create_all_tables()
        db = SessionLocal()
        try:
            ensure_default_admin(db)
            cls.test_admin_email = f"admin_test_{os.urandom(4).hex()}@stocksense.ai"
            cls.test_admin_uname = f"admintest_{os.urandom(4).hex()}"
            cls.test_admin_password = "TestAdminPassword123!"
            test_admin = User(
                email=cls.test_admin_email,
                username=cls.test_admin_uname,
                full_name="Test Admin",
                hashed_password=hash_password(cls.test_admin_password),
                is_active=True,
                is_superuser=True,
            )
            db.add(test_admin)
            db.commit()
            db.refresh(test_admin)
            cls.test_admin_id = test_admin.id
        finally:
            db.close()
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        db = SessionLocal()
        try:
            u = db.query(User).filter(User.id == cls.test_admin_id).first()
            if u:
                db.delete(u)
                db.commit()
        finally:
            db.close()

    def test_legacy_default_admin_is_deactivated(self):
        db = SessionLocal()
        try:
            legacy = db.query(User).filter(User.email == "admin@stocksense.ai").first()
            if legacy:
                self.assertFalse(legacy.is_superuser)
                self.assertFalse(legacy.is_active)
        finally:
            db.close()

    def test_admin_users_requires_auth(self):
        res = self.client.get("/api/admin/users")
        self.assertEqual(res.status_code, 401)

    def test_non_admin_forbidden(self):
        unique_email = f"member_{os.urandom(4).hex()}@stocksense.ai"
        unique_uname = f"member_{os.urandom(4).hex()}"
        reg = self.client.post("/api/auth/register", json={
            "email": unique_email,
            "username": unique_uname,
            "password": "Password123!",
            "full_name": "Regular Member"
        })
        self.assertEqual(reg.status_code, 201)
        token = reg.json()["access_token"]
        self.assertFalse(reg.json()["user"]["is_superuser"])

        res = self.client.get("/api/admin/users", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(res.status_code, 403)

    def test_admin_can_list_search_and_update_users(self):
        # Register a regular user first
        target_email = f"registered_{os.urandom(4).hex()}@stocksense.ai"
        target_uname = f"reguser_{os.urandom(4).hex()}"
        reg_res = self.client.post("/api/auth/register", json={
            "email": target_email,
            "username": target_uname,
            "password": "Password123!",
            "full_name": "Priya Nair"
        })
        self.assertEqual(reg_res.status_code, 201)
        target_id = reg_res.json()["user"]["id"]

        # Sign in as test administrator
        login_res = self.client.post("/api/auth/login", json={
            "email": self.test_admin_email,
            "password": self.test_admin_password
        })
        self.assertEqual(login_res.status_code, 200)
        admin_user = login_res.json()["user"]
        self.assertTrue(admin_user["is_superuser"])
        admin_headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

        # List all registered users
        list_res = self.client.get("/api/admin/users", headers=admin_headers)
        self.assertEqual(list_res.status_code, 200)
        data = list_res.json()
        self.assertIn("stats", data)
        self.assertGreaterEqual(data["stats"]["total_users"], 2)
        emails = [u["email"] for u in data["users"]]
        self.assertIn(target_email, emails)
        self.assertIn(self.test_admin_email, emails)

        # Search for target registered person
        search_res = self.client.get(f"/api/admin/users?search={target_uname}", headers=admin_headers)
        self.assertEqual(search_res.status_code, 200)
        self.assertEqual(search_res.json()["count"], 1)
        self.assertEqual(search_res.json()["users"][0]["full_name"], "Priya Nair")

        # Deactivate & reactivate target user
        patch_res = self.client.patch(
            f"/api/admin/users/{target_id}",
            headers=admin_headers,
            json={"is_active": False}
        )
        self.assertEqual(patch_res.status_code, 200)
        self.assertFalse(patch_res.json()["is_active"])

        reactivate = self.client.patch(
            f"/api/admin/users/{target_id}",
            headers=admin_headers,
            json={"is_active": True}
        )
        self.assertEqual(reactivate.status_code, 200)
        self.assertTrue(reactivate.json()["is_active"])

        # Self-deactivation must be prevented
        self_patch = self.client.patch(
            f"/api/admin/users/{admin_user['id']}",
            headers=admin_headers,
            json={"is_active": False}
        )
        self.assertEqual(self_patch.status_code, 400)


if __name__ == "__main__":
    unittest.main()
