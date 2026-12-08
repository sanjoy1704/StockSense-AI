from datetime import datetime, timezone
from typing import List, Optional, Dict, Any

DEMO_DATA_DISCLAIMER = "DEMO DATA: Stock prices, indices, and financial figures are simulated sample data for Phase 1 architecture verification. Live Yahoo Finance / NSE / BSE integration will activate in Phase 2."

INDICES_DATA: List[Dict[str, Any]] = [
    {
        "symbol": "^NSEI",
        "name": "NIFTY 50",
        "value": 24345.85,
        "change": 142.30,
        "percent_change": 0.59,
        "high": 24388.10,
        "low": 24210.45,
        "status": "OPEN",
        "is_demo": True
    },
    {
        "symbol": "^BSESN",
        "name": "SENSEX",
        "value": 80115.40,
        "change": 425.60,
        "percent_change": 0.53,
        "high": 80250.00,
        "low": 79820.15,
        "status": "OPEN",
        "is_demo": True
    },
    {
        "symbol": "^NSEBANK",
        "name": "NIFTY BANK",
        "value": 52140.20,
        "change": -85.40,
        "percent_change": -0.16,
        "high": 52310.00,
        "low": 51990.75,
        "status": "OPEN",
        "is_demo": True
    },
    {
        "symbol": "^CNXIT",
        "name": "NIFTY IT",
        "value": 41850.60,
        "change": 380.20,
        "percent_change": 0.92,
        "high": 42005.10,
        "low": 41530.80,
        "status": "OPEN",
        "is_demo": True
    }
]

SAMPLE_STOCKS: List[Dict[str, Any]] = [
    {
        "symbol": "RELIANCE.NS",
        "name": "Reliance Industries Limited",
        "exchange": "NSE",
        "sector": "Energy & Conglomerate",
        "description": "Reliance Industries Limited is an Indian multinational conglomerate company, headquartered in Mumbai. Its businesses include energy, petrochemicals, natural gas, retail, telecommunications, mass media, and textiles.",
        "price": 1285.50,
        "change": 14.25,
        "percent_change": 1.12,
        "open": 1275.00,
        "previous_close": 1271.25,
        "day_high": 1292.00,
        "day_low": 1270.10,
        "fifty_two_week_high": 1608.80,
        "fifty_two_week_low": 1180.00,
        "market_cap": "₹17.38 Lakh Cr",
        "pe_ratio": 24.8,
        "dividend_yield": 0.39,
        "beta": 1.05,
        "volume": "8.42M",
        "avg_volume": "7.95M",
        "sparkline": [1260.0, 1264.5, 1268.0, 1271.25, 1275.0, 1281.0, 1285.5],
        "history": [
            {"timestamp": "2026-11-18", "price": 1260.0, "volume": 6800000},
            {"timestamp": "2026-11-19", "price": 1264.5, "volume": 7200000},
            {"timestamp": "2026-11-20", "price": 1268.0, "volume": 7500000},
            {"timestamp": "2026-11-21", "price": 1271.25, "volume": 8100000},
            {"timestamp": "2026-11-22", "price": 1275.0, "volume": 8400000},
            {"timestamp": "2026-11-23", "price": 1281.0, "volume": 8900000},
            {"timestamp": "2026-11-24", "price": 1285.50, "volume": 8420000}
        ]
    },
    {
        "symbol": "TCS.NS",
        "name": "Tata Consultancy Services Ltd",
        "exchange": "NSE",
        "sector": "Information Technology",
        "description": "Tata Consultancy Services is an Indian multinational information technology services and consulting company headquartered in Mumbai. It is a part of the Tata Group and operates in 150 locations across 46 countries.",
        "price": 4150.25,
        "change": 48.75,
        "percent_change": 1.19,
        "open": 4110.00,
        "previous_close": 4101.50,
        "day_high": 4165.00,
        "day_low": 4105.00,
        "fifty_two_week_high": 4585.90,
        "fifty_two_week_low": 3620.00,
        "market_cap": "₹15.02 Lakh Cr",
        "pe_ratio": 30.5,
        "dividend_yield": 1.32,
        "beta": 0.72,
        "volume": "2.15M",
        "avg_volume": "1.98M",
        "sparkline": [4080.0, 4095.0, 4110.0, 4101.5, 4125.0, 4140.0, 4150.25],
        "history": [
            {"timestamp": "2026-11-18", "price": 4080.0, "volume": 1800000},
            {"timestamp": "2026-11-19", "price": 4095.0, "volume": 1950000},
            {"timestamp": "2026-11-20", "price": 4110.0, "volume": 2050000},
            {"timestamp": "2026-11-21", "price": 4101.5, "volume": 1900000},
            {"timestamp": "2026-11-22", "price": 4125.0, "volume": 2100000},
            {"timestamp": "2026-11-23", "price": 4140.0, "volume": 2200000},
            {"timestamp": "2026-11-24", "price": 4150.25, "volume": 2150000}
        ]
    },
    {
        "symbol": "INFY.NS",
        "name": "Infosys Limited",
        "exchange": "NSE",
        "sector": "Information Technology",
        "description": "Infosys Limited is an Indian multinational information technology company that provides business consulting, information technology and outsourcing services.",
        "price": 1892.40,
        "change": 18.60,
        "percent_change": 0.99,
        "open": 1878.00,
        "previous_close": 1873.80,
        "day_high": 1899.50,
        "day_low": 1872.00,
        "fifty_two_week_high": 1991.45,
        "fifty_two_week_low": 1358.35,
        "market_cap": "₹7.85 Lakh Cr",
        "pe_ratio": 29.1,
        "dividend_yield": 2.25,
        "beta": 0.88,
        "volume": "5.60M",
        "avg_volume": "6.10M",
        "sparkline": [1845.0, 1858.0, 1869.0, 1873.8, 1880.0, 1888.0, 1892.4],
        "history": [
            {"timestamp": "2026-11-18", "price": 1845.0, "volume": 5200000},
            {"timestamp": "2026-11-19", "price": 1858.0, "volume": 5400000},
            {"timestamp": "2026-11-20", "price": 1869.0, "volume": 5800000},
            {"timestamp": "2026-11-21", "price": 1873.8, "volume": 6000000},
            {"timestamp": "2026-11-22", "price": 1880.0, "volume": 5700000},
            {"timestamp": "2026-11-23", "price": 1888.0, "volume": 5900000},
            {"timestamp": "2026-11-24", "price": 1892.4, "volume": 5600000}
        ]
    },
    {
        "symbol": "HDFCBANK.NS",
        "name": "HDFC Bank Limited",
        "exchange": "NSE",
        "sector": "Banking & Financial Services",
        "description": "HDFC Bank Limited is an Indian banking and financial services company headquartered in Mumbai. It is India's largest private sector bank by assets and market capitalization.",
        "price": 1745.80,
        "change": -11.20,
        "percent_change": -0.64,
        "open": 1760.00,
        "previous_close": 1757.00,
        "day_high": 1764.50,
        "day_low": 1740.00,
        "fifty_two_week_high": 1794.00,
        "fifty_two_week_low": 1363.55,
        "market_cap": "₹13.29 Lakh Cr",
        "pe_ratio": 19.8,
        "dividend_yield": 1.12,
        "beta": 0.95,
        "volume": "11.2M",
        "avg_volume": "13.5M",
        "sparkline": [1770.0, 1765.0, 1762.0, 1757.0, 1754.0, 1748.0, 1745.8],
        "history": [
            {"timestamp": "2026-11-18", "price": 1770.0, "volume": 12000000},
            {"timestamp": "2026-11-19", "price": 1765.0, "volume": 11500000},
            {"timestamp": "2026-11-20", "price": 1762.0, "volume": 13100000},
            {"timestamp": "2026-11-21", "price": 1757.0, "volume": 12800000},
            {"timestamp": "2026-11-22", "price": 1754.0, "volume": 11900000},
            {"timestamp": "2026-11-23", "price": 1748.0, "volume": 12400000},
            {"timestamp": "2026-11-24", "price": 1745.8, "volume": 11200000}
        ]
    },
    {
        "symbol": "ICICIBANK.NS",
        "name": "ICICI Bank Limited",
        "exchange": "NSE",
        "sector": "Banking & Financial Services",
        "description": "ICICI Bank Limited is an Indian multinational bank and financial services company headquartered in Mumbai with registered office in Vadodara.",
        "price": 1262.15,
        "change": 8.35,
        "percent_change": 0.67,
        "open": 1256.00,
        "previous_close": 1253.80,
        "day_high": 1268.00,
        "day_low": 1252.10,
        "fifty_two_week_high": 1332.90,
        "fifty_two_week_low": 918.00,
        "market_cap": "₹8.89 Lakh Cr",
        "pe_ratio": 18.2,
        "dividend_yield": 0.79,
        "beta": 1.10,
        "volume": "8.75M",
        "avg_volume": "9.20M",
        "sparkline": [1240.0, 1246.0, 1251.0, 1253.8, 1258.0, 1260.0, 1262.15],
        "history": [
            {"timestamp": "2026-11-18", "price": 1240.0, "volume": 8100000},
            {"timestamp": "2026-11-19", "price": 1246.0, "volume": 8400000},
            {"timestamp": "2026-11-20", "price": 1251.0, "volume": 8900000},
            {"timestamp": "2026-11-21", "price": 1253.8, "volume": 9100000},
            {"timestamp": "2026-11-22", "price": 1258.0, "volume": 8700000},
            {"timestamp": "2026-11-23", "price": 1260.0, "volume": 8600000},
            {"timestamp": "2026-11-24", "price": 1262.15, "volume": 8750000}
        ]
    },
    {
        "symbol": "SBIN.NS",
        "name": "State Bank of India",
        "exchange": "NSE",
        "sector": "Public Sector Banking",
        "description": "State Bank of India is a public sector bank and financial services statutory body. It is the largest state-owned bank in India.",
        "price": 812.30,
        "change": -3.40,
        "percent_change": -0.42,
        "open": 818.00,
        "previous_close": 815.70,
        "day_high": 821.50,
        "day_low": 809.00,
        "fifty_two_week_high": 912.00,
        "fifty_two_week_low": 555.25,
        "market_cap": "₹7.25 Lakh Cr",
        "pe_ratio": 10.9,
        "dividend_yield": 1.70,
        "beta": 1.28,
        "volume": "14.1M",
        "avg_volume": "15.8M",
        "sparkline": [825.0, 822.0, 819.0, 815.7, 816.0, 814.0, 812.3],
        "history": [
            {"timestamp": "2026-11-18", "price": 825.0, "volume": 13900000},
            {"timestamp": "2026-11-19", "price": 822.0, "volume": 14200000},
            {"timestamp": "2026-11-20", "price": 819.0, "volume": 15100000},
            {"timestamp": "2026-11-21", "price": 815.7, "volume": 14800000},
            {"timestamp": "2026-11-22", "price": 816.0, "volume": 14500000},
            {"timestamp": "2026-11-23", "price": 814.0, "volume": 14000000},
            {"timestamp": "2026-11-24", "price": 812.3, "volume": 14100000}
        ]
    },
    {
        "symbol": "ITC.NS",
        "name": "ITC Limited",
        "exchange": "NSE",
        "sector": "FMCG & Diversified",
        "description": "ITC Limited is an Indian conglomerate company headquartered in Kolkata. Its businesses include FMCG, hotels, paperboards, packaging, agri-business, and information technology.",
        "price": 472.60,
        "change": 4.10,
        "percent_change": 0.88,
        "open": 469.00,
        "previous_close": 468.50,
        "day_high": 475.00,
        "day_low": 468.00,
        "fifty_two_week_high": 526.55,
        "fifty_two_week_low": 399.30,
        "market_cap": "₹5.91 Lakh Cr",
        "pe_ratio": 27.6,
        "dividend_yield": 2.91,
        "beta": 0.61,
        "volume": "9.30M",
        "avg_volume": "10.4M",
        "sparkline": [462.0, 464.0, 467.0, 468.5, 470.0, 471.5, 472.6],
        "history": [
            {"timestamp": "2026-11-18", "price": 462.0, "volume": 9100000},
            {"timestamp": "2026-11-19", "price": 464.0, "volume": 9400000},
            {"timestamp": "2026-11-20", "price": 467.0, "volume": 9800000},
            {"timestamp": "2026-11-21", "price": 468.5, "volume": 10200000},
            {"timestamp": "2026-11-22", "price": 470.0, "volume": 9700000},
            {"timestamp": "2026-11-23", "price": 471.5, "volume": 9500000},
            {"timestamp": "2026-11-24", "price": 472.6, "volume": 9300000}
        ]
    },
    {
        "symbol": "LT.NS",
        "name": "Larsen & Toubro Limited",
        "exchange": "NSE",
        "sector": "Engineering & Construction",
        "description": "Larsen & Toubro is an Indian multinational conglomerate company with business interests in engineering, construction, manufacturing, technology, information technology, and financial services.",
        "price": 3610.00,
        "change": 32.50,
        "percent_change": 0.91,
        "open": 3585.00,
        "previous_close": 3577.50,
        "day_high": 3628.00,
        "day_low": 3580.00,
        "fifty_two_week_high": 3948.60,
        "fifty_two_week_low": 2980.00,
        "market_cap": "₹4.96 Lakh Cr",
        "pe_ratio": 36.4,
        "dividend_yield": 0.94,
        "beta": 1.15,
        "volume": "1.78M",
        "avg_volume": "1.92M",
        "sparkline": [3530.0, 3545.0, 3560.0, 3577.5, 3590.0, 3600.0, 3610.0],
        "history": [
            {"timestamp": "2026-11-18", "price": 3530.0, "volume": 1600000},
            {"timestamp": "2026-11-19", "price": 3545.0, "volume": 1720000},
            {"timestamp": "2026-11-20", "price": 3560.0, "volume": 1850000},
            {"timestamp": "2026-11-21", "price": 3577.5, "volume": 1900000},
            {"timestamp": "2026-11-22", "price": 3590.0, "volume": 1820000},
            {"timestamp": "2026-11-23", "price": 3600.0, "volume": 1750000},
            {"timestamp": "2026-11-24", "price": 3610.0, "volume": 1780000}
        ]
    },
    {
        "symbol": "BHARTIARTL.NS",
        "name": "Bharti Airtel Limited",
        "exchange": "NSE",
        "sector": "Telecommunications",
        "description": "Bharti Airtel Limited is an Indian multinational telecommunications services company based in New Delhi. It operates in 18 countries across South Asia and Africa.",
        "price": 1618.75,
        "change": 22.10,
        "percent_change": 1.38,
        "open": 1600.00,
        "previous_close": 1596.65,
        "day_high": 1625.00,
        "day_low": 1598.00,
        "fifty_two_week_high": 1779.00,
        "fifty_two_week_low": 985.00,
        "market_cap": "₹9.20 Lakh Cr",
        "pe_ratio": 64.2,
        "dividend_yield": 0.50,
        "beta": 0.78,
        "volume": "4.20M",
        "avg_volume": "4.80M",
        "sparkline": [1565.0, 1578.0, 1590.0, 1596.65, 1605.0, 1612.0, 1618.75],
        "history": [
            {"timestamp": "2026-11-18", "price": 1565.0, "volume": 3900000},
            {"timestamp": "2026-11-19", "price": 1578.0, "volume": 4100000},
            {"timestamp": "2026-11-20", "price": 1590.0, "volume": 4500000},
            {"timestamp": "2026-11-21", "price": 1596.65, "volume": 4700000},
            {"timestamp": "2026-11-22", "price": 1605.0, "volume": 4300000},
            {"timestamp": "2026-11-23", "price": 1612.0, "volume": 4250000},
            {"timestamp": "2026-11-24", "price": 1618.75, "volume": 4200000}
        ]
    },
    {
        "symbol": "TATAMOTORS.NS",
        "name": "Tata Motors Limited",
        "exchange": "NSE",
        "sector": "Automotive",
        "description": "Tata Motors Limited is an Indian multinational automotive manufacturing company, headquartered in Mumbai. It is part of the Tata Group conglomerate.",
        "price": 820.50,
        "change": 9.40,
        "percent_change": 1.16,
        "open": 814.00,
        "previous_close": 811.10,
        "day_high": 826.00,
        "day_low": 812.00,
        "fifty_two_week_high": 1179.00,
        "fifty_two_week_low": 670.00,
        "market_cap": "₹3.01 Lakh Cr",
        "pe_ratio": 9.8,
        "dividend_yield": 0.73,
        "beta": 1.45,
        "volume": "6.80M",
        "avg_volume": "7.50M",
        "sparkline": [805.0, 808.0, 810.0, 811.1, 814.0, 818.0, 820.5],
        "history": [
            {"timestamp": "2026-11-18", "price": 805.0, "volume": 6200000},
            {"timestamp": "2026-11-19", "price": 808.0, "volume": 6500000},
            {"timestamp": "2026-11-20", "price": 810.0, "volume": 7100000},
            {"timestamp": "2026-11-21", "price": 811.1, "volume": 7300000},
            {"timestamp": "2026-11-22", "price": 814.0, "volume": 6900000},
            {"timestamp": "2026-11-23", "price": 818.0, "volume": 6850000},
            {"timestamp": "2026-11-24", "price": 820.5, "volume": 6800000}
        ]
    }
]

SAMPLE_NEWS: List[Dict[str, Any]] = [
    {
        "id": "news-101",
        "title": "Reliance Industries expands green hydrogen capacity with new gigawatt facility",
        "publisher": "Financial Express (Demo)",
        "published_at": "2026-11-24T09:30:00Z",
        "url": "https://example.com/demo/reliance-green-hydrogen",
        "summary": "Reliance Industries announced further capital deployment into its clean energy division in Jamnagar, targeting enhanced green hydrogen production.",
        "sentiment": "POSITIVE",
        "sentiment_score": 0.88,
        "related_symbols": ["RELIANCE.NS"],
        "event_category": "Corporate Expansion",
        "is_demo": True
    },
    {
        "id": "news-102",
        "title": "TCS secures multi-year digital transformation deal with European logistics giant",
        "publisher": "Mint (Demo)",
        "published_at": "2026-11-24T08:15:00Z",
        "url": "https://example.com/demo/tcs-europe-deal",
        "summary": "Tata Consultancy Services has bagged a landmark cloud transformation and enterprise AI contract valued over $450 million.",
        "sentiment": "POSITIVE",
        "sentiment_score": 0.92,
        "related_symbols": ["TCS.NS"],
        "event_category": "Product / Contract Win",
        "is_demo": True
    },
    {
        "id": "news-103",
        "title": "RBI monetary policy committee maintains repo rate; banking sector margins under review",
        "publisher": "The Economic Times (Demo)",
        "published_at": "2026-11-23T14:45:00Z",
        "url": "https://example.com/demo/rbi-repo-rate",
        "summary": "The Reserve Bank of India kept the key repo rate unchanged, emphasizing inflation vigilance while private banks navigate deposit cost pressures.",
        "sentiment": "NEUTRAL",
        "sentiment_score": 0.54,
        "related_symbols": ["HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS"],
        "event_category": "RBI Policy",
        "is_demo": True
    },
    {
        "id": "news-104",
        "title": "Bharti Airtel gains mobile subscriber market share in 5G expansion drive",
        "publisher": "Business Standard (Demo)",
        "published_at": "2026-11-23T11:20:00Z",
        "url": "https://example.com/demo/airtel-subscriber-gain",
        "summary": "Airtel registered 1.8 million active subscriber additions in the latest reporting period, outpacing rivals in ARPU growth.",
        "sentiment": "POSITIVE",
        "sentiment_score": 0.84,
        "related_symbols": ["BHARTIARTL.NS"],
        "event_category": "Revenue & Growth",
        "is_demo": True
    },
    {
        "id": "news-105",
        "title": "Global tech spending slowdown triggers cautious guidance for Indian IT tier-1 players",
        "publisher": "Reuters India (Demo)",
        "published_at": "2026-11-22T16:00:00Z",
        "url": "https://example.com/demo/it-spending-slowdown",
        "summary": "Analysts flag discretionary IT expenditure headwinds across North America, prompting conservative quarterly margin outlooks for major exporters.",
        "sentiment": "NEGATIVE",
        "sentiment_score": -0.65,
        "related_symbols": ["INFY.NS", "TCS.NS"],
        "event_category": "Operational Risk",
        "is_demo": True
    }
]

class DemoDataService:
    @staticmethod
    def get_market_overview() -> Dict[str, Any]:
        return {
            "market_status": "OPEN",
            "last_updated": datetime.now(timezone.utc).isoformat(),
            "indices": INDICES_DATA,
            "is_demo": True,
            "disclaimer": DEMO_DATA_DISCLAIMER
        }

    @staticmethod
    def get_all_stocks(limit: int = 50) -> Dict[str, Any]:
        stocks_summary = []
        for stock in SAMPLE_STOCKS[:limit]:
            stocks_summary.append({
                "symbol": stock["symbol"],
                "name": stock["name"],
                "exchange": stock["exchange"],
                "sector": stock["sector"],
                "price": stock["price"],
                "change": stock["change"],
                "percent_change": stock["percent_change"],
                "volume": stock["volume"],
                "market_cap": stock["market_cap"],
                "pe_ratio": stock.get("pe_ratio"),
                "sparkline": stock.get("sparkline", []),
                "is_demo": True
            })

        return {
            "total": len(SAMPLE_STOCKS),
            "count": len(stocks_summary),
            "data_source": DEMO_DATA_DISCLAIMER,
            "is_demo": True,
            "stocks": stocks_summary
        }

    @staticmethod
    def search_stocks(query: str) -> Dict[str, Any]:
        if not query or not query.strip():
            return DemoDataService.get_all_stocks()

        q = query.strip().lower()
        matched = []
        for stock in SAMPLE_STOCKS:
            if (
                q in stock["symbol"].lower()
                or q in stock["name"].lower()
                or q in stock["sector"].lower()
                or q in stock["symbol"].split(".")[0].lower()
            ):
                matched.append({
                    "symbol": stock["symbol"],
                    "name": stock["name"],
                    "exchange": stock["exchange"],
                    "sector": stock["sector"],
                    "price": stock["price"],
                    "change": stock["change"],
                    "percent_change": stock["percent_change"],
                    "volume": stock["volume"],
                    "market_cap": stock["market_cap"],
                    "pe_ratio": stock.get("pe_ratio"),
                    "sparkline": stock.get("sparkline", []),
                    "is_demo": True
                })

        return {
            "total": len(SAMPLE_STOCKS),
            "count": len(matched),
            "data_source": DEMO_DATA_DISCLAIMER,
            "is_demo": True,
            "stocks": matched
        }

    @staticmethod
    def get_stock_detail(symbol: str) -> Optional[Dict[str, Any]]:
        normalized = symbol.strip().upper()
        # Handle cases where user passed 'RELIANCE' without '.NS'
        target_stock = None
        for stock in SAMPLE_STOCKS:
            if stock["symbol"].upper() == normalized or stock["symbol"].split(".")[0].upper() == normalized:
                target_stock = stock
                break

        if not target_stock:
            return None

        result = dict(target_stock)
        result["last_updated"] = datetime.now(timezone.utc).isoformat()
        result["data_source"] = DEMO_DATA_DISCLAIMER
        result["is_demo"] = True
        return result

    @staticmethod
    def get_news(symbol: Optional[str] = None) -> Dict[str, Any]:
        articles = SAMPLE_NEWS
        if symbol:
            sym = symbol.strip().upper()
            articles = [
                art for art in SAMPLE_NEWS
                if any(sym in s.upper() for s in art.get("related_symbols", []))
            ]

        return {
            "total": len(articles),
            "data_source": DEMO_DATA_DISCLAIMER,
            "is_demo": True,
            "articles": articles
        }

demo_data_service = DemoDataService()
