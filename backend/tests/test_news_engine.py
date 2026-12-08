import os
import sys
import uuid
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.main import app
from app.database.session import get_db, SessionLocal, create_all_tables
from app.services.news_service import news_service, BaseNewsProvider
from app.models.entities import NewsArticle, NewsStockMapping, Stock

class MockNewsProvider(BaseNewsProvider):
    def __init__(self):
        self.run_id = uuid.uuid4().hex[:8]

    def fetch_news_for_symbol(self, symbol: str):
        return [
            {
                "id": f"mock-news-1-{self.run_id}",
                "title": f"Reliance Industries announces major $1B green hydrogen expansion in Gujarat [{self.run_id}]",
                "publisher": "Mint Financial",
                "published_at": "2026-11-24T10:00:00Z",
                "url": f"https://example.com/news/reliance-green-hydrogen-{self.run_id}",
                "summary": "Reliance Industries expands clean energy manufacturing capacity with state-of-the-art facility.",
                "related_symbols": ["RELIANCE.NS"]
            },
            {
                "id": f"mock-news-2-{self.run_id}",
                "title": f"Tata Consultancy Services bags landmark European digital banking contract [{self.run_id}]",
                "publisher": "Economic Times",
                "published_at": "2026-11-24T11:00:00Z",
                "url": f"https://example.com/news/tcs-deal-{self.run_id}",
                "summary": "TCS signs enterprise cloud transformation agreement spanning multi-year delivery.",
                "related_symbols": ["TCS.NS"]
            }
        ]

class TestPhase4NewsEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        create_all_tables()
        cls.client = TestClient(app)
        cls.db: Session = SessionLocal()
        # Inject mock provider for test isolation
        cls.orig_provider = news_service.provider
        news_service.provider = MockNewsProvider()

    @classmethod
    def tearDownClass(cls):
        news_service.provider = cls.orig_provider
        cls.db.close()

    def test_content_hash_deterministic(self):
        h1 = news_service.compute_content_hash("Reliance Expands Hydrogen", "https://news.com/1")
        h2 = news_service.compute_content_hash("Reliance Expands Hydrogen", "https://news.com/1")
        h3 = news_service.compute_content_hash("Different Title", "https://news.com/1")
        self.assertEqual(h1, h2)
        self.assertNotEqual(h1, h3)
        self.assertEqual(len(h1), 64)

    def test_company_keyword_extraction(self):
        symbols = news_service.extract_related_symbols(
            title="Mukesh Ambani outlines Reliance Jio 5G rollout",
            summary="RIL targets expanding mobile subscriber market share across telecom sectors."
        )
        self.assertIn("RELIANCE.NS", symbols)

        it_symbols = news_service.extract_related_symbols(
            title="Tata Consultancy Services and Infosys lead IT rally",
            summary="Strong discretionary spending in North America lifts Indian technology exporters."
        )
        self.assertIn("TCS.NS", it_symbols)
        self.assertIn("INFY.NS", it_symbols)

    def test_news_ingestion_and_deduplication(self):
        # Dedicated mock provider with unique test run id
        test_uid = uuid.uuid4().hex[:6]
        class DedicatedMockProvider(BaseNewsProvider):
            def fetch_news_for_symbol(self, symbol: str):
                return [{
                    "id": f"dedup-test-{test_uid}",
                    "title": f"Unique Test Article {test_uid} for Reliance Industries",
                    "publisher": "Mint Financial",
                    "published_at": "2026-11-24T10:00:00Z",
                    "url": f"https://example.com/news/dedup-test-{test_uid}",
                    "summary": "Reliance Industries expands clean energy manufacturing capacity.",
                    "related_symbols": ["RELIANCE.NS"]
                }]

        orig = news_service.provider
        news_service.provider = DedicatedMockProvider()
        try:
            # 1. First Ingestion must insert the brand new article
            res = news_service.ingest_articles_for_symbols(["RELIANCE.NS"], self.db)
            self.assertEqual(res["status"], "success")
            self.assertGreaterEqual(res["total_inserted"], 1)

            # 2. Second Ingestion with same articles must detect duplicate
            res2 = news_service.ingest_articles_for_symbols(["RELIANCE.NS"], self.db)
            self.assertEqual(res2["status"], "success")
            self.assertGreaterEqual(res2["total_duplicates"], 1)
        finally:
            news_service.provider = orig

    def test_get_news_endpoints(self):
        # Ingest test articles
        self.client.post("/api/news/ingest")

        # GET /api/news
        res = self.client.get("/api/news")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertGreater(data["total"], 0)
        first_article = data["articles"][0]
        self.assertIn("title", first_article)
        self.assertIn("publisher", first_article)
        self.assertIn("published_at", first_article)
        self.assertIn("url", first_article)

        # GET /api/news/company/RELIANCE.NS
        company_res = self.client.get("/api/news/company/RELIANCE.NS")
        self.assertEqual(company_res.status_code, 200)
        company_data = company_res.json()
        self.assertGreater(company_data["total"], 0)

        # GET /api/news/{id}
        art_id = first_article["id"]
        detail_res = self.client.get(f"/api/news/{art_id}")
        self.assertEqual(detail_res.status_code, 200)
        self.assertEqual(detail_res.json()["title"], first_article["title"])

        # GET /api/news/999999 (Not Found)
        nf_res = self.client.get("/api/news/999999")
        self.assertEqual(nf_res.status_code, 404)

if __name__ == "__main__":
    unittest.main()
