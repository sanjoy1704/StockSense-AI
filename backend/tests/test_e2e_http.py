"""
End-to-End Live HTTP Integration Test
Starts real Uvicorn server on a dynamically allocated free port and tests real HTTP socket traffic
"""
import time
import threading
import urllib.request
import json
import socket
import uvicorn
import unittest

from app.main import app

def get_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]

class UvicornServerThread(threading.Thread):
    def __init__(self, host="127.0.0.1", port=None):
        super().__init__()
        self.host = host
        self.port = port or get_free_port()
        self.config = uvicorn.Config(app=app, host=self.host, port=self.port, log_level="error")
        self.server = uvicorn.Server(config=self.config)
        self.daemon = True

    def run(self):
        self.server.run()

    def stop(self):
        self.server.should_exit = True

class TestLiveE2E(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server_thread = UvicornServerThread(host="127.0.0.1")
        cls.port = cls.server_thread.port
        cls.server_thread.start()
        # Wait up to 5 seconds for server to be ready
        for _ in range(25):
            time.sleep(0.2)
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{cls.port}/api/health", timeout=1) as resp:
                    if resp.status == 200:
                        break
            except Exception:
                pass

    @classmethod
    def tearDownClass(cls):
        cls.server_thread.stop()

    def _get_json(self, path):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", headers={"Origin": "http://localhost:3000"})
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            headers = dict(resp.info())
            return resp.status, data, headers

    def test_live_health_endpoint(self):
        status, data, headers = self._get_json("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(data["status"], "healthy")
        self.assertIn("access-control-allow-origin", headers)

    def test_live_market_overview(self):
        status, data, _ = self._get_json("/api/market/overview")
        self.assertEqual(status, 200)
        self.assertGreaterEqual(len(data["indices"]), 3)

    def test_live_stocks_list(self):
        status, data, _ = self._get_json("/api/stocks")
        self.assertEqual(status, 200)
        self.assertGreaterEqual(len(data["stocks"]), 5)

    def test_live_stocks_search(self):
        status, data, _ = self._get_json("/api/stocks/search?q=TCS")
        self.assertEqual(status, 200)
        self.assertGreaterEqual(data["count"], 1)
        self.assertTrue(any(s["symbol"] == "TCS.NS" for s in data["stocks"]))

    def test_live_stock_detail(self):
        status, data, _ = self._get_json("/api/stocks/RELIANCE.NS")
        self.assertEqual(status, 200)
        self.assertEqual(data["symbol"], "RELIANCE.NS")
        self.assertIn("fifty_two_week_high", data)
        self.assertIn("history", data)

    def test_live_news(self):
        status, data, _ = self._get_json("/api/news")
        self.assertEqual(status, 200)
        self.assertGreater(data["total"], 0)

if __name__ == "__main__":
    unittest.main()
