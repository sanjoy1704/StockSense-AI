"""
Unit & Integration Tests for Phase 8:
Background Processing, APScheduler, Celery Task Abstraction,
Conversation Export, and System Diagnostics.
"""

import unittest
import json
from datetime import datetime, timezone
from fastapi.testclient import TestClient

from app.main import app
from app.database.session import SessionLocal, get_db
from app.models.entities import User, ChatSession, ChatHistory
from app.core.security import hash_password, create_access_token
from app.services.scheduler_service import (
    scheduler_service, BaseTask, NewsIngestionTask,
    MarketCacheRefreshTask, VectorIndexSyncTask, CeleryTaskAdapter
)
from app.services.export_service import export_service

class TestPhase8SchedulerAndExport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        cls.db = SessionLocal()

        # Create isolated test user
        cls.test_email = f"phase8_user_{int(datetime.now().timestamp())}@stocksense.ai"
        cls.test_username = f"phase8_{int(datetime.now().timestamp())}"
        cls.user = User(
            email=cls.test_email,
            username=cls.test_username,
            hashed_password=hash_password("SecurePhase8Pass!"),
            is_active=True
        )
        cls.db.add(cls.user)
        cls.db.commit()
        cls.db.refresh(cls.user)

        cls.token = create_access_token(data={"sub": str(cls.user.id)})
        cls.auth_headers = {"Authorization": f"Bearer {cls.token}"}

        # Create a sample conversation session with messages and citations
        cls.session = ChatSession(
            user_id=cls.user.id,
            title="Reliance Hydrogen & Green Energy Strategy"
        )
        cls.db.add(cls.session)
        cls.db.commit()
        cls.db.refresh(cls.session)

        # Append user message
        cls.user_msg = ChatHistory(
            session_id=cls.session.id,
            role="user",
            content="Why did Reliance Industries expand green hydrogen in Gujarat?"
        )
        cls.db.add(cls.user_msg)

        # Append assistant message with structured 7-section content & citations
        citations = [
            {
                "citation_id": 1,
                "title": "Reliance commits ₹5.95 lakh crore green energy push in Gujarat",
                "publisher": "Economic Times",
                "published_at": "2026-11-20T10:00:00Z",
                "url": "https://economictimes.indiatimes.com/news/ril-green-energy"
            }
        ]
        cls.assistant_msg = ChatHistory(
            session_id=cls.session.id,
            role="assistant",
            content=(
                "### 1. Executive Summary\n"
                "Reliance Industries committed ₹5.95 lakh crore towards green energy and hydrogen [1].\n\n"
                "### 2. Verified Facts & Financial Metrics\n"
                "- Investment commitment: ₹5.95 lakh crore.\n\n"
                "### 3. Recent Corporate Developments\n"
                "MoU signed with Gujarat Government for gigafactories.\n\n"
                "### 4. Market Context & Valuation\n"
                "Current Quote: ₹1,351.00 (+1.25%).\n\n"
                "### 5. FinBERT Sentiment Analysis\n"
                "FinBERT classified news as POSITIVE (0.92 confidence).\n\n"
                "### 6. Important Risks & Financial Factors\n"
                "Long payback horizon and supply chain execution risks.\n\n"
                "### 7. Citations & References\n"
                "[1] Economic Times — Reliance commits ₹5.95 lakh crore green energy push"
            ),
            citations_json=json.dumps(citations)
        )
        cls.db.add(cls.assistant_msg)
        cls.db.commit()

    @classmethod
    def tearDownClass(cls):
        try:
            cls.db.query(ChatHistory).filter(ChatHistory.session_id == cls.session.id).delete()
            cls.db.query(ChatSession).filter(ChatSession.id == cls.session.id).delete()
            cls.db.query(User).filter(User.id == cls.user.id).delete()
            cls.db.commit()
        except Exception:
            cls.db.rollback()
        finally:
            cls.db.close()

    def test_scheduler_initialization_and_tasks(self):
        """Verify scheduler initializes with expected tasks and stats."""
        status = scheduler_service.get_status()
        self.assertIn("is_running", status)
        self.assertIn("registered_tasks", status)
        self.assertIn("news_ingestion", status["registered_tasks"])
        self.assertIn("market_cache_refresh", status["registered_tasks"])
        self.assertIn("vector_index_sync", status["registered_tasks"])
        self.assertIn("task_stats", status)

    def test_celery_task_adapter_schema(self):
        """Verify Celery task definitions are production ready."""
        defs = CeleryTaskAdapter.get_celery_task_definitions()
        self.assertTrue(defs.get("celery_ready"))
        self.assertIn("redis://", defs.get("broker_url"))
        tasks = defs.get("registered_tasks", [])
        self.assertEqual(len(tasks), 3)
        task_names = [t["name"] for t in tasks]
        self.assertIn("tasks.ingest_market_news", task_names)
        self.assertIn("tasks.refresh_market_cache", task_names)
        self.assertIn("tasks.sync_vector_index", task_names)

    def test_manual_task_execution(self):
        """Verify executing a task directly updates execution history and stats."""
        result = scheduler_service.execute_task("market_cache_refresh")
        self.assertIn(result.get("status"), ["success", "partial_success", "error"])

        status = scheduler_service.get_status()
        stats = status["task_stats"]["market_cache_refresh"]
        self.assertGreaterEqual(stats["runs_count"], 1)
        self.assertIsNotNone(stats["last_run"])
        self.assertGreaterEqual(stats["last_duration_sec"], 0.0)

    def test_scheduler_api_endpoints(self):
        """Test FastAPI /api/scheduler endpoints."""
        # 1. Get status
        res = self.client.get("/api/scheduler/status")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("backend", data)
        self.assertIn("registered_tasks", data)

        # 2. List tasks
        res = self.client.get("/api/scheduler/tasks")
        self.assertEqual(res.status_code, 200)
        tasks_data = res.json()
        self.assertEqual(tasks_data["total_tasks"], 3)

        # 3. Pause and Start
        res = self.client.post("/api/scheduler/pause")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "success")

        res = self.client.post("/api/scheduler/start")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "success")

        # 4. Trigger valid task
        res = self.client.post("/api/scheduler/trigger/market_cache_refresh")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "executed")

        # 5. Trigger invalid task (404)
        res = self.client.post("/api/scheduler/trigger/invalid_task_xyz")
        self.assertEqual(res.status_code, 404)

    def test_export_chat_session_markdown(self):
        """Verify chat export in Markdown contains structured report and disclaimers."""
        res = self.client.get(
            f"/api/chat/sessions/{self.session.id}/export?format=markdown",
            headers=self.auth_headers
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn("text/markdown", res.headers.get("content-type", ""))
        md = res.text

        # Check critical report components
        self.assertIn("# StockSense AI — Financial Intelligence Research Report", md)
        self.assertIn("Reliance Hydrogen & Green Energy Strategy", md)
        self.assertIn("Executive Summary", md)
        self.assertIn("Verified Evidence & Citation Index", md)
        self.assertIn("Economic Times", md)
        self.assertIn("Regulatory & Compliance Disclaimer", md)
        self.assertIn("SEBI", md)

    def test_export_chat_session_json(self):
        """Verify chat export in JSON contains structured metadata and messages."""
        res = self.client.get(
            f"/api/chat/sessions/{self.session.id}/export?format=json",
            headers=self.auth_headers
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn("application/json", res.headers.get("content-type", ""))
        data = res.json()

        self.assertIn("session", data)
        self.assertEqual(data["session"]["title"], "Reliance Hydrogen & Green Energy Strategy")
        self.assertEqual(data["messages_count"], 2)
        self.assertIn("messages", data)
        self.assertIn("export_metadata", data)
        self.assertEqual(data["export_metadata"]["platform"], "StockSense AI")

    def test_export_chat_session_text(self):
        """Verify chat export in plain text format."""
        res = self.client.get(
            f"/api/chat/sessions/{self.session.id}/export?format=text",
            headers=self.auth_headers
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn("text/plain", res.headers.get("content-type", ""))
        txt = res.text
        self.assertIn("STOCKSENSE AI — FINANCIAL RESEARCH SUMMARY", txt)
        self.assertIn("Reliance Hydrogen & Green Energy Strategy", txt)
        self.assertIn("DISCLAIMER:", txt)

    def test_quick_export_endpoint(self):
        """Verify single-turn quick export for on-demand guest reports."""
        payload = {
            "question": "What is the repo rate stance of RBI MPC?",
            "answer": "### 1. Executive Summary\nRBI kept repo rate steady at 6.50% [1].",
            "symbol": "^NSEI",
            "market_context": {
                "symbol": "^NSEI",
                "price": 25349.65,
                "change_percent": 0.45,
                "pe_ratio": 22.8
            },
            "citations": [
                {
                    "citation_id": 1,
                    "title": "RBI Monetary Policy Committee maintains status quo",
                    "publisher": "Reuters",
                    "url": "https://reuters.com/rbi-policy"
                }
            ],
            "format": "markdown"
        }

        # 1. Test Markdown format
        res_md = self.client.post("/api/chat/export-quick", json=payload)
        self.assertEqual(res_md.status_code, 200)
        self.assertIn("Spot Financial Intelligence Report", res_md.text)
        self.assertIn("RBI Monetary Policy Committee", res_md.text)
        self.assertIn("25,349.65", res_md.text)

        # 2. Test JSON format
        payload["format"] = "json"
        res_json = self.client.post("/api/chat/export-quick", json=payload)
        self.assertEqual(res_json.status_code, 200)
        data = res_json.json()
        self.assertEqual(data["question"], payload["question"])
        self.assertEqual(len(data["citations"]), 1)

    def test_system_diagnostics_endpoint(self):
        """Verify /api/system/status provides consolidated health diagnostics."""
        res = self.client.get("/api/system/status")
        self.assertEqual(res.status_code, 200)
        data = res.json()

        self.assertEqual(data["status"], "operational")
        self.assertEqual(data["service"], "StockSense AI")
        self.assertEqual(data["version"], "0.8.0")
        self.assertIn("database", data)
        self.assertIn("market_provider", data)
        self.assertIn("ai_engine", data)
        self.assertIn("vector_store", data)
        self.assertIn("scheduler", data)
        self.assertTrue(data["database"]["tables_detected"] >= 10)


if __name__ == "__main__":
    unittest.main()
