import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from sqlalchemy import inspect
from app.main import app
from app.database.session import engine, create_all_tables
from app.core.security import hash_password, verify_password, create_access_token, decode_access_token

class TestPhase3AuthAndDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        create_all_tables()
        cls.client = TestClient(app)

    def test_schema_all_11_tables_exist(self):
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        expected_tables = [
            "users",
            "stocks",
            "stock_prices",
            "news_articles",
            "news_stock_mapping",
            "sentiment_results",
            "detected_events",
            "watchlists",
            "chat_sessions",
            "chat_history",
            "rag_documents"
        ]
        for tbl in expected_tables:
            self.assertIn(tbl, tables, f"Expected table '{tbl}' was not found in database schema.")

    def test_security_bcrypt_hashing(self):
        plain = "SecureMarketPass2026!"
        hashed = hash_password(plain)
        self.assertNotEqual(plain, hashed)
        self.assertTrue(hashed.startswith("$2b$") or hashed.startswith("$2a$"))
        self.assertTrue(verify_password(plain, hashed))
        self.assertFalse(verify_password("WrongPassword!", hashed))

    def test_security_jwt_token_flow(self):
        payload = {"sub": "99", "email": "trader@stocksense.ai"}
        token = create_access_token(payload)
        self.assertIsInstance(token, str)
        self.assertGreater(len(token), 30)

        decoded = decode_access_token(token)
        self.assertIsNotNone(decoded)
        self.assertEqual(decoded["sub"], "99")
        self.assertEqual(decoded["email"], "trader@stocksense.ai")

    def test_user_registration_and_login_flow(self):
        unique_email = f"user_{os.urandom(4).hex()}@stocksense.ai"
        unique_uname = f"trader_{os.urandom(4).hex()}"

        # 1. Register
        reg_res = self.client.post("/api/auth/register", json={
            "email": unique_email,
            "username": unique_uname,
            "password": "Password123!",
            "full_name": "Senior Equity Trader"
        })
        self.assertEqual(reg_res.status_code, 201)
        reg_data = reg_res.json()
        self.assertIn("access_token", reg_data)
        token = reg_data["access_token"]
        user = reg_data["user"]
        self.assertEqual(user["email"], unique_email)
        self.assertEqual(user["username"], unique_uname)

        # 2. Duplicate registration attempt should fail
        dup_res = self.client.post("/api/auth/register", json={
            "email": unique_email,
            "username": f"other_{unique_uname}",
            "password": "Password123!"
        })
        self.assertEqual(dup_res.status_code, 400)

        # 3. Login with credentials
        login_res = self.client.post("/api/auth/login", json={
            "email": unique_email,
            "password": "Password123!"
        })
        self.assertEqual(login_res.status_code, 200)
        login_data = login_res.json()
        self.assertIn("access_token", login_data)

        # 4. Login with invalid password
        bad_login = self.client.post("/api/auth/login", json={
            "email": unique_email,
            "password": "WrongPassword!"
        })
        self.assertEqual(bad_login.status_code, 401)

        # 5. Access profile /api/auth/me
        headers = {"Authorization": f"Bearer {token}"}
        me_res = self.client.get("/api/auth/me", headers=headers)
        self.assertEqual(me_res.status_code, 200)
        self.assertEqual(me_res.json()["email"], unique_email)

    def test_unauthenticated_protected_endpoint(self):
        res = self.client.get("/api/auth/me")
        self.assertEqual(res.status_code, 401)

    def test_watchlist_crud_flow(self):
        unique_email = f"wl_user_{os.urandom(4).hex()}@stocksense.ai"
        unique_uname = f"wl_trader_{os.urandom(4).hex()}"
        reg = self.client.post("/api/auth/register", json={
            "email": unique_email,
            "username": unique_uname,
            "password": "Password123!"
        }).json()
        headers = {"Authorization": f"Bearer {reg['access_token']}"}

        # 1. Watchlist should initially be empty
        init_res = self.client.get("/api/watchlist", headers=headers)
        self.assertEqual(init_res.status_code, 200)
        self.assertEqual(init_res.json()["total"], 0)

        # 2. Add RELIANCE.NS to watchlist
        add_res = self.client.post("/api/watchlist", headers=headers, json={
            "symbol": "RELIANCE.NS",
            "notes": "Core bluechip energy holding"
        })
        self.assertEqual(add_res.status_code, 201)
        add_data = add_res.json()
        self.assertEqual(add_data["symbol"], "RELIANCE.NS")
        self.assertIsNotNone(add_data["price"])

        # 3. Adding duplicate should return 400
        dup_add = self.client.post("/api/watchlist", headers=headers, json={
            "symbol": "RELIANCE"
        })
        self.assertEqual(dup_add.status_code, 400)

        # 4. Add TCS.NS
        self.client.post("/api/watchlist", headers=headers, json={"symbol": "TCS.NS"})

        # 5. List watchlist items
        list_res = self.client.get("/api/watchlist", headers=headers)
        self.assertEqual(list_res.status_code, 200)
        self.assertEqual(list_res.json()["total"], 2)

        # 6. Delete RELIANCE.NS from watchlist
        del_res = self.client.delete("/api/watchlist/RELIANCE.NS", headers=headers)
        self.assertEqual(del_res.status_code, 200)

        # 7. Verify only 1 remains
        post_del = self.client.get("/api/watchlist", headers=headers).json()
        self.assertEqual(post_del["total"], 1)
        self.assertEqual(post_del["items"][0]["symbol"], "TCS.NS")

    def test_chat_session_and_history_flow(self):
        unique_email = f"chat_user_{os.urandom(4).hex()}@stocksense.ai"
        unique_uname = f"chat_trader_{os.urandom(4).hex()}"
        reg = self.client.post("/api/auth/register", json={
            "email": unique_email,
            "username": unique_uname,
            "password": "Password123!"
        }).json()
        headers = {"Authorization": f"Bearer {reg['access_token']}"}

        # 1. Create a session
        sess_res = self.client.post("/api/chat/sessions", headers=headers, json={
            "title": "Reliance Q2 Performance Query"
        })
        self.assertEqual(sess_res.status_code, 201)
        sess_data = sess_res.json()
        sess_id = sess_data["id"]

        # 2. Add user message
        msg1 = self.client.post(f"/api/chat/sessions/{sess_id}/messages", headers=headers, json={
            "role": "user",
            "content": "Why is Reliance Industries moving today?"
        })
        self.assertEqual(msg1.status_code, 201)

        # 3. Add assistant response
        msg2 = self.client.post(f"/api/chat/sessions/{sess_id}/messages", headers=headers, json={
            "role": "assistant",
            "content": "Reliance Industries is currently trading at ₹1,351.00 (-1.92%). Recent news indicates fair value adjustments.",
            "citations_json": '["https://finance.yahoo.com/news/reliance"]'
        })
        self.assertEqual(msg2.status_code, 201)

        # 4. Fetch full session conversation
        get_sess = self.client.get(f"/api/chat/sessions/{sess_id}", headers=headers)
        self.assertEqual(get_sess.status_code, 200)
        messages = get_sess.json()["messages"]
        self.assertEqual(len(messages), 2)
        self.assertEqual(messages[0]["role"], "user")
        self.assertEqual(messages[1]["role"], "assistant")

if __name__ == "__main__":
    unittest.main()
