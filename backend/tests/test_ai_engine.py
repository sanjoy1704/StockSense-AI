"""
StockSense AI — Phase 5 AI & NLP Engine Test Suite
Tests:
1. FinBERT Financial Sentiment Analysis (Positive, Negative, Neutral, Negations, Probabilities)
2. Indian Company, Regulator & Index Entity Extraction
3. 15-Category Financial Event Classification
4. Grounded Factor Extraction & Numerical Preservation
5. Database Persistence (sentiment_results, detected_events, news_stock_mapping)
6. FastAPI AI Router Endpoints (/api/ai/analyze-text, /api/ai/events, /api/ai/sentiment-summary)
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
from app.models.entities import NewsArticle, SentimentResult, DetectedEvent, NewsStockMapping, Stock
from app.ai_engine.sentiment import financial_sentiment_analyzer
from app.ai_engine.entity_extractor import company_entity_extractor
from app.ai_engine.event_classifier import financial_event_classifier
from app.ai_engine.factor_extractor import financial_factor_extractor
from app.ai_engine.nlp_engine import nlp_engine

class TestPhase5AIEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        create_all_tables()
        cls.client = TestClient(app)
        cls.db: Session = SessionLocal()

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    # --- 1. FinBERT Financial Sentiment Analysis Tests ---
    def test_sentiment_positive_market_news(self):
        text = "Reliance Industries reports stellar Q3 profit surge, beating Street estimates with record 22% EBITDA margin expansion."
        res = financial_sentiment_analyzer.analyze_text(text)
        self.assertEqual(res["sentiment"], "POSITIVE")
        self.assertGreaterEqual(res["confidence"], 0.60)
        self.assertIn("probabilities", res)
        self.assertGreater(res["probabilities"]["positive"], res["probabilities"]["negative"])
        self.assertIn("disclaimer", res)

    def test_sentiment_negative_distress_news(self):
        text = "Company slumps to heavy net loss amid regulatory penalties, debt default risks and sharp revenue drop."
        res = financial_sentiment_analyzer.analyze_text(text)
        self.assertEqual(res["sentiment"], "NEGATIVE")
        self.assertGreaterEqual(res["confidence"], 0.60)
        self.assertGreater(res["probabilities"]["negative"], res["probabilities"]["positive"])

    def test_sentiment_neutral_administrative_news(self):
        text = "Board of Directors meeting scheduled for next Thursday to review statutory compliance disclosures."
        res = financial_sentiment_analyzer.analyze_text(text)
        self.assertEqual(res["sentiment"], "NEUTRAL")
        self.assertGreater(res["probabilities"]["neutral"], 0.35)

    def test_sentiment_contextual_negation(self):
        # Negation turning a positive word negative: "not good" / "failed to grow"
        text = "The enterprise failed to show any growth and was unable to achieve profitability this quarter."
        res = financial_sentiment_analyzer.analyze_text(text)
        self.assertEqual(res["sentiment"], "NEGATIVE")

    # --- 2. Company & Financial Entity Extraction Tests ---
    def test_company_entity_extraction(self):
        text = "Mukesh Ambani announced that Reliance Jio and Tata Consultancy Services signed an enterprise cloud agreement."
        entities = company_entity_extractor.extract_entities(text)
        symbols = entities["symbols"]
        self.assertIn("RELIANCE.NS", symbols)
        self.assertIn("TCS.NS", symbols)

        company_names = [c["name"] for c in entities["companies"]]
        self.assertTrue(any("Reliance" in name for name in company_names))
        self.assertTrue(any("Tata Consultancy" in name for name in company_names))

    def test_institution_and_index_extraction(self):
        text = "RBI Monetary Policy Committee held rates steady as NIFTY 50 and SENSEX closed near record highs under SEBI oversight."
        entities = company_entity_extractor.extract_entities(text)

        inst_names = [inst["name"] for inst in entities["institutions"]]
        self.assertTrue(any("Reserve Bank of India" in name or "RBI" in name for name in inst_names))
        self.assertTrue(any("SEBI" in name for name in inst_names))

        self.assertIn("^NSEI", entities["symbols"])
        self.assertIn("^BSESN", entities["symbols"])

    # --- 3. Financial Event Classification Tests ---
    def test_event_classification_earnings(self):
        text = "Infosys delivers solid Q3 results with net profit jumping 12% YoY and operating margin reaching 21.5%."
        ev = financial_event_classifier.classify_event(text)
        self.assertEqual(ev["primary_event"], "Earnings results")
        self.assertGreaterEqual(ev["confidence"], 0.60)

    def test_event_classification_dividend(self):
        text = "Board of Directors declared an interim dividend of Rs 18 per equity share with record date set for next month."
        ev = financial_event_classifier.classify_event(text)
        self.assertEqual(ev["primary_event"], "Dividend announcements")

    def test_event_classification_corporate_expansion(self):
        text = "L&T announces new Rs 5,000 crore capex plan for green hydrogen plant and manufacturing capacity expansion."
        ev = financial_event_classifier.classify_event(text)
        self.assertEqual(ev["primary_event"], "Corporate expansion")

    def test_event_classification_rbi_policy(self):
        text = "RBI Governor Shaktikanta Das announces MPC decision to hold the repo rate unchanged at 6.50%."
        ev = financial_event_classifier.classify_event(text)
        self.assertEqual(ev["primary_event"], "RBI policy")

    # --- 4. Grounded Factor Extraction Tests ---
    def test_factor_extraction_numerical_accuracy(self):
        text = "Reliance Industries reported total revenue of ₹25,400 crore and net profit of ₹4,200 crore, while operating margin expanded 14.5%."
        factors = financial_factor_extractor.extract_factors(text)
        self.assertTrue(factors["has_numerical_evidence"])

        figs_text = " ".join(factors["numerical_figures"])
        self.assertTrue("25,400" in figs_text or "4,200" in figs_text)

        # Ensure percentages are captured
        self.assertTrue(any("14.5%" in p for p in factors["percentages"]))

        # Check factor categories
        self.assertIn("revenue", factors["factors"])
        self.assertIn("net_profit", factors["factors"])
        self.assertIn("margins", factors["factors"])

    def test_factor_extraction_never_fabricates(self):
        text = "The company announced a routine management reshuffle without disclosing any financial numbers."
        factors = financial_factor_extractor.extract_factors(text)
        self.assertEqual(len(factors["numerical_figures"]), 0)
        self.assertNotIn("revenue", factors["factors"])
        self.assertNotIn("net_profit", factors["factors"])

    # --- 5. Database Persistence & Pipeline Integration Tests ---
    def test_nlp_engine_process_and_persist(self):
        test_uid = uuid.uuid4().hex[:8]
        # Create a fresh test article in database
        article = NewsArticle(
            article_uid=f"test-nlp-{test_uid}",
            title=f"Tata Motors reports 15% revenue growth to ₹32,000 crore on strong JLR sales [{test_uid}]",
            publisher="Financial Express",
            published_at=datetime.now(timezone.utc),
            url=f"https://example.com/test-nlp-{test_uid}",
            content_hash=f"hash-{test_uid}",
            summary="Tata Motors posted strong performance with significant revenue expansion and margin growth.",
            source="test_runner"
        )
        self.db.add(article)
        self.db.commit()
        self.db.refresh(article)

        # Run process and persist
        result = nlp_engine.process_and_persist(article.id, self.db)
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["article_id"], article.id)

        # Verify SentimentResult table
        sent_row = self.db.query(SentimentResult).filter(SentimentResult.news_id == article.id).first()
        self.assertIsNotNone(sent_row)
        self.assertEqual(sent_row.sentiment_label, "POSITIVE")
        self.assertGreater(sent_row.confidence_score, 0.5)

        # Verify DetectedEvent table
        event_row = self.db.query(DetectedEvent).filter(DetectedEvent.news_id == article.id).first()
        self.assertIsNotNone(event_row)
        self.assertIn(event_row.event_category, ["Revenue growth", "Earnings results", "Corporate expansion"])

    # --- 6. FastAPI AI Router HTTP Endpoint Tests ---
    def test_api_analyze_text_endpoint(self):
        payload = {
            "text": "Infosys shares jump 5% as quarterly revenue surges to ₹38,000 crore and management announces dividend."
        }
        res = self.client.post("/api/ai/analyze-text", json=payload)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("sentiment", data)
        self.assertIn("entities", data)
        self.assertIn("event", data)
        self.assertIn("factors", data)
        self.assertEqual(data["sentiment"]["sentiment"], "POSITIVE")
        self.assertIn("INFY.NS", data["entities"]["symbols"])

    def test_api_events_endpoint(self):
        res = self.client.get("/api/ai/events")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertGreaterEqual(data["total_categories"], 15)
        cat_names = [c["category"] for c in data["categories"]]
        self.assertIn("Earnings results", cat_names)
        self.assertIn("RBI policy", cat_names)
        self.assertIn("Merger and acquisition", cat_names)

    def test_api_sentiment_summary_endpoint(self):
        res = self.client.get("/api/ai/sentiment-summary")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("counts", data)
        self.assertIn("percentages", data)
        self.assertIn("POSITIVE", data["counts"])
        self.assertIn("NEGATIVE", data["counts"])
        self.assertIn("NEUTRAL", data["counts"])

if __name__ == "__main__":
    unittest.main()
