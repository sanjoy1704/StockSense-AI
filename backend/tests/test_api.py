import os
import sys
import unittest

# Ensure app package is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from app.main import app
from app.providers.yfinance_provider import yfinance_provider

class TestStockSenseAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_root_endpoint(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["service"], "StockSense AI")
        self.assertIn("endpoints", data)

    def test_health_check(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "healthy")
        self.assertEqual(data["service"], "StockSense AI")
        self.assertIn("timestamp", data)

    def test_market_overview(self):
        response = self.client.get("/api/market/overview")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("market_status", data)
        self.assertIn("indices", data)
        indices = data["indices"]
        self.assertGreaterEqual(len(indices), 3)
        symbols = [idx["symbol"] for idx in indices]
        self.assertIn("^NSEI", symbols)
        self.assertIn("^BSESN", symbols)
        self.assertIn("^NSEBANK", symbols)

    def test_stock_listing(self):
        response = self.client.get("/api/stocks")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertGreater(data["total"], 0)
        self.assertGreater(data["count"], 0)
        stocks = data["stocks"]
        self.assertGreaterEqual(len(stocks), 5)
        
        first_stock = stocks[0]
        self.assertIn("symbol", first_stock)
        self.assertIn("name", first_stock)
        self.assertIn("exchange", first_stock)
        self.assertIn("sector", first_stock)
        self.assertIn("price", first_stock)

    def test_stock_search_by_symbol(self):
        response = self.client.get("/api/stocks/search?q=RELIANCE")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertGreaterEqual(data["count"], 1)
        symbols = [s["symbol"] for s in data["stocks"]]
        self.assertTrue(any("RELIANCE" in s for s in symbols))

    def test_stock_search_by_name(self):
        response = self.client.get("/api/stocks/search?q=infosys")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertGreaterEqual(data["count"], 1)

    def test_stock_search_no_match(self):
        response = self.client.get("/api/stocks/search?q=XYZUNKNOWN12345")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["count"], 0)
        self.assertEqual(data["stocks"], [])

    def test_stock_detail_success(self):
        response = self.client.get("/api/stocks/RELIANCE.NS")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["symbol"], "RELIANCE.NS")
        self.assertIn("fifty_two_week_high", data)
        self.assertIn("fifty_two_week_low", data)
        self.assertIn("history", data)

    def test_stock_detail_without_ns_suffix(self):
        response = self.client.get("/api/stocks/TCS")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["symbol"], "TCS.NS")

    def test_stock_history_endpoint(self):
        response = self.client.get("/api/stocks/RELIANCE.NS/history?period=1mo&interval=1d")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["symbol"], "RELIANCE.NS")
        self.assertEqual(data["period"], "1mo")
        self.assertIn("data", data)
        self.assertGreater(data["count"], 0)
        first_bar = data["data"][0]
        self.assertIn("time", first_bar)
        self.assertIn("open", first_bar)
        self.assertIn("high", first_bar)
        self.assertIn("low", first_bar)
        self.assertIn("close", first_bar)

    def test_ticker_normalization(self):
        self.assertEqual(yfinance_provider.normalize_symbol("reliance"), "RELIANCE.NS")
        self.assertEqual(yfinance_provider.normalize_symbol("tcs.ns"), "TCS.NS")
        self.assertEqual(yfinance_provider.normalize_symbol("500325"), "500325.BO")
        self.assertEqual(yfinance_provider.normalize_symbol("^NSEI"), "^NSEI")

    def test_market_news(self):
        response = self.client.get("/api/news")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertGreater(data["total"], 0)
        articles = data["articles"]
        self.assertGreater(len(articles), 0)

    def test_market_news_filter(self):
        response = self.client.get("/api/news?symbol=RELIANCE.NS")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertGreater(len(data["articles"]), 0)

if __name__ == "__main__":
    unittest.main()
