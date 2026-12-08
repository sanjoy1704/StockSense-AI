"""
StockSense AI — Phase 7 Advanced RAG Pipeline & Chatbot Test Suite
Tests:
1. Query Analyzer & Intent Classifier (Company-specific, Comparison, Macro, Metrics)
2. Multi-Source Context Assembler (FAISS + yfinance + FinBERT)
3. 7-Section Grounded Financial Synthesis Engine & Uncertainty Boundaries
4. Chatbot Orchestrator & Database Persistence (chat_sessions, chat_history)
5. FastAPI Chat Endpoints (/api/chat/ask, /api/chat/sessions)
"""

import os
import sys
import uuid
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.main import app
from app.database.session import SessionLocal, create_all_tables
from app.models.entities import User, ChatSession, ChatHistory, NewsArticle
from app.core.security import hash_password, create_access_token
from app.ai_engine.query_analyzer import financial_query_analyzer
from app.ai_engine.context_assembler import context_assembler
from app.ai_engine.synthesis_engine import synthesis_engine
from app.ai_engine.chatbot import stocksense_chatbot
from app.ai_engine.rag_service import rag_service

class TestPhase7RAGChatbot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        create_all_tables()
        cls.client = TestClient(app)
        cls.db: Session = SessionLocal()

        # Create test user for authenticated session tests
        cls.test_email = f"rag_user_{uuid.uuid4().hex[:6]}@example.com"
        cls.user = User(
            email=cls.test_email,
            username=f"raguser_{uuid.uuid4().hex[:6]}",
            hashed_password=hash_password("SecretPass123!"),
            is_active=True
        )
        cls.db.add(cls.user)
        cls.db.commit()
        cls.db.refresh(cls.user)

        cls.token = create_access_token({"sub": str(cls.user.id)})
        cls.auth_headers = {"Authorization": f"Bearer {cls.token}"}

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    # --- 1. Query Analyzer & Intent Classification Tests ---
    def test_query_analyzer_company_specific(self):
        plan = financial_query_analyzer.analyze_query("Why is Reliance Industries expanding green hydrogen in Gujarat?")
        self.assertEqual(plan["intent"], "COMPANY_SPECIFIC")
        self.assertEqual(plan["primary_symbol"], "RELIANCE.NS")
        self.assertFalse(plan["is_comparison"])

    def test_query_analyzer_comparison(self):
        plan = financial_query_analyzer.analyze_query("Compare TCS and Infosys quarterly earnings and margins")
        self.assertEqual(plan["intent"], "COMPANY_COMPARISON")
        self.assertTrue(plan["is_comparison"])
        self.assertIn("TCS.NS", plan["all_symbols"])
        self.assertIn("INFY.NS", plan["all_symbols"])

    def test_query_analyzer_macro_policy(self):
        plan = financial_query_analyzer.analyze_query("What is the impact of RBI repo rate decision on the banking sector?")
        self.assertEqual(plan["intent"], "MACRO_POLICY")

    def test_query_analyzer_financial_metrics(self):
        plan = financial_query_analyzer.analyze_query("What is HDFC Bank P/E ratio and 52-week high?")
        self.assertEqual(plan["intent"], "FINANCIAL_METRICS")
        self.assertIn("HDFCBANK.NS", plan["all_symbols"])
        self.assertTrue(plan["requires_market_data"])

    # --- 2. Grounded Synthesis Engine Tests ---
    def test_synthesis_engine_7_sections_produced(self):
        # Mock context payload
        mock_context = {
            "has_evidence": True,
            "chunks": [
                {
                    "text": "Reliance Industries announces ₹25,000 crore green hydrogen expansion in Gujarat.",
                    "publisher": "Mint Financial",
                    "published_at": "2026-11-24T10:00:00Z",
                    "event_category": "Corporate expansion",
                    "sentiment": "POSITIVE",
                    "symbols": ["RELIANCE.NS"]
                }
            ],
            "citations": [
                {
                    "citation_num": 1,
                    "label": "[1]",
                    "publisher": "Mint Financial",
                    "published_at": "2026-11-24T10:00:00Z",
                    "url": "https://example.com/news/1",
                    "similarity_score": 0.88
                }
            ],
            "market_data": {
                "RELIANCE.NS": {
                    "price": 1350.0,
                    "change": 15.0,
                    "change_percent": 1.12,
                    "high_52w": 1608.0,
                    "low_52w": 1120.0,
                    "pe_ratio": 24.5,
                    "data_source": "yfinance"
                }
            },
            "query_plan": {"all_symbols": ["RELIANCE.NS"], "primary_symbol": "RELIANCE.NS"}
        }

        res = synthesis_engine.synthesize_answer("Why is Reliance expanding?", mock_context)
        ans = res["answer"]

        # Verify all 7 required sections are in answer
        self.assertIn("### 1. Executive Summary", ans)
        self.assertIn("### 2. Verified Facts & Metrics", ans)
        self.assertIn("### 3. Recent Corporate Developments", ans)
        self.assertIn("### 4. Market Context & Valuation", ans)
        self.assertIn("### 5. FinBERT Sentiment Analysis", ans)
        self.assertIn("### 6. Important Risks & Financial Factors", ans)
        self.assertIn("### 7. Citations & References", ans)
        self.assertIn("[1]", ans)

    def test_synthesis_engine_uncertainty_boundary_on_empty_evidence(self):
        empty_context = {
            "has_evidence": False,
            "chunks": [],
            "citations": [],
            "market_data": {},
            "query_plan": {"primary_symbol": "UNKNOWN.NS"}
        }
        res = synthesis_engine.synthesize_answer("Tell me about Unknown Corp", empty_context)
        ans = res["answer"]
        self.assertIn("No verified financial news, filings, or active trading records were found", ans)

    # --- 3. Chatbot Orchestrator & Session Persistence Tests ---
    def test_chatbot_answer_and_db_persistence(self):
        test_uid = uuid.uuid4().hex[:6]
        # Ingest a sample article first
        article = NewsArticle(
            article_uid=f"chat-test-{test_uid}",
            title=f"Infosys signs $1B cloud transformation contract with European banks [{test_uid}]",
            publisher="Economic Times",
            published_at=datetime.now(timezone.utc),
            url=f"https://example.com/chat-{test_uid}",
            content_hash=f"chat-hash-{test_uid}",
            summary="Infosys reports strong digital contract momentum.",
            source="test_pipeline"
        )
        self.db.add(article)
        self.db.commit()
        self.db.refresh(article)
        rag_service.index_article(article.id, self.db)

        # Ask chatbot
        chat_res = stocksense_chatbot.answer_question(
            question=f"What is the deal size for Infosys cloud agreement? [{test_uid}]",
            session_id=None,
            symbol="INFY.NS",
            user_id=self.user.id,
            db=self.db
        )

        self.assertIn("answer", chat_res)
        self.assertIsNotNone(chat_res["session_id"])
        self.assertEqual(chat_res["query_plan"]["primary_symbol"], "INFY.NS")

        # Verify chat history rows in DB
        history = self.db.query(ChatHistory).filter(ChatHistory.session_id == chat_res["session_id"]).all()
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0].role, "user")
        self.assertEqual(history[1].role, "assistant")
        self.assertIsNotNone(history[1].citations_json)

    # --- 4. FastAPI Chat Router HTTP Endpoints Tests ---
    def test_api_chat_ask_endpoint(self):
        payload = {
            "question": "What is the latest revenue growth for Tata Motors?",
            "symbol": "TATAMOTORS.NS"
        }
        res = self.client.post("/api/chat/ask", json=payload, headers=self.auth_headers)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("answer", data)
        self.assertIn("citations", data)
        self.assertIn("market_context", data)
        self.assertIn("query_plan", data)

    def test_api_chat_ask_unauthenticated_guest(self):
        payload = {
            "question": "How did State Bank of India perform?",
            "symbol": "SBIN.NS"
        }
        # Calling without auth headers must succeed for guests
        res = self.client.post("/api/chat/ask", json=payload)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("answer", data)

    def test_api_chat_ask_with_model_selection(self):
        payload = {
            "question": "What is the valuation multiple for Infosys?",
            "symbol": "INFY.NS",
            "model": "stocksense-quant"
        }
        res = self.client.post("/api/chat/ask", json=payload, headers=self.auth_headers)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("answer", data)
        self.assertEqual(data.get("model"), "stocksense-quant")
        self.assertIn("Quant", data.get("engine", ""))

if __name__ == "__main__":
    unittest.main()
