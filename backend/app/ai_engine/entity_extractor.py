"""
StockSense AI — Company & Financial Entity Extractor
Identifies Indian equities, NSE/BSE tickers, financial institutions, and market indices
from natural language headlines and financial disclosures.
"""

import re
from typing import Dict, Any, List, Set, Optional

# Indian Equities Universe with Multi-Alias, BSE Scrip Code, and Corporate Subsidiary Mappings
INDIAN_EQUITY_ENTITIES = [
    {
        "name": "Reliance Industries Limited",
        "symbol": "RELIANCE.NS",
        "bse_symbol": "RELIANCE.BO",
        "bse_code": "500325.BO",
        "sector": "Energy & Conglomerate",
        "keywords": ["reliance", "ril", "mukesh ambani", "jio", "reliance retail", "reliance jio", "reliance industries"]
    },
    {
        "name": "Tata Consultancy Services Limited",
        "symbol": "TCS.NS",
        "bse_symbol": "TCS.BO",
        "bse_code": "532540.BO",
        "sector": "Information Technology",
        "keywords": ["tcs", "tata consultancy services", "tata consultancy", "tata sons it"]
    },
    {
        "name": "Infosys Limited",
        "symbol": "INFY.NS",
        "bse_symbol": "INFY.BO",
        "bse_code": "500209.BO",
        "sector": "Information Technology",
        "keywords": ["infosys", "infy", "salil parekh", "narayana murthy"]
    },
    {
        "name": "HDFC Bank Limited",
        "symbol": "HDFCBANK.NS",
        "bse_symbol": "HDFCBANK.BO",
        "bse_code": "500180.BO",
        "sector": "Banking & Financial Services",
        "keywords": ["hdfc bank", "hdfc", "housing development finance corporation"]
    },
    {
        "name": "ICICI Bank Limited",
        "symbol": "ICICIBANK.NS",
        "bse_symbol": "ICICIBANK.BO",
        "bse_code": "532174.BO",
        "sector": "Banking & Financial Services",
        "keywords": ["icici bank", "icici", "icici prudential", "icici lombard"]
    },
    {
        "name": "State Bank of India",
        "symbol": "SBIN.NS",
        "bse_symbol": "SBIN.BO",
        "bse_code": "500112.BO",
        "sector": "Public Sector Banking",
        "keywords": ["state bank of india", "sbi", "state bank", "yono sbi"]
    },
    {
        "name": "Larsen & Toubro Limited",
        "symbol": "LT.NS",
        "bse_symbol": "LT.BO",
        "bse_code": "500510.BO",
        "sector": "Infrastructure & Engineering",
        "keywords": ["larsen & toubro", "l&t", "larsen and toubro", "lnt"]
    },
    {
        "name": "ITC Limited",
        "symbol": "ITC.NS",
        "bse_symbol": "ITC.BO",
        "bse_code": "500875.BO",
        "sector": "Fast Moving Consumer Goods",
        "keywords": ["itc", "itc limited", "itc hotels"]
    },
    {
        "name": "Bharti Airtel Limited",
        "symbol": "BHARTIARTL.NS",
        "bse_symbol": "BHARTIARTL.BO",
        "bse_code": "532454.BO",
        "sector": "Telecommunications",
        "keywords": ["bharti airtel", "airtel", "sunil mittal"]
    },
    {
        "name": "Tata Motors Limited",
        "symbol": "TATAMOTORS.NS",
        "bse_symbol": "TATAMOTORS.BO",
        "bse_code": "500570.BO",
        "sector": "Automotive",
        "keywords": ["tata motors", "jaguar land rover", "jlr", "tata passenger vehicles"]
    },
    {
        "name": "Sun Pharmaceutical Industries",
        "symbol": "SUNPHARMA.NS",
        "bse_symbol": "SUNPHARMA.BO",
        "bse_code": "524715.BO",
        "sector": "Pharmaceuticals",
        "keywords": ["sun pharma", "sun pharmaceutical", "dilip shanghvi"]
    },
    {
        "name": "Bajaj Finance Limited",
        "symbol": "BAJFINANCE.NS",
        "bse_symbol": "BAJFINANCE.BO",
        "bse_code": "500034.BO",
        "sector": "Non-Banking Financial",
        "keywords": ["bajaj finance", "bajaj finserv", "sanjiv bajaj"]
    },
    {
        "name": "Maruti Suzuki India Limited",
        "symbol": "MARUTI.NS",
        "bse_symbol": "MARUTI.BO",
        "bse_code": "532500.BO",
        "sector": "Automotive",
        "keywords": ["maruti suzuki", "maruti"]
    },
    {
        "name": "Axis Bank Limited",
        "symbol": "AXISBANK.NS",
        "bse_symbol": "AXISBANK.BO",
        "bse_code": "532215.BO",
        "sector": "Banking & Financial Services",
        "keywords": ["axis bank", "axis"]
    },
    {
        "name": "Kotak Mahindra Bank Limited",
        "symbol": "KOTAKBANK.NS",
        "bse_symbol": "KOTAKBANK.BO",
        "bse_code": "500247.BO",
        "sector": "Banking & Financial Services",
        "keywords": ["kotak mahindra bank", "kotak bank", "uday kotak"]
    },
    {
        "name": "Hindustan Unilever Limited",
        "symbol": "HINDUNILVR.NS",
        "bse_symbol": "HINDUNILVR.BO",
        "bse_code": "500696.BO",
        "sector": "Fast Moving Consumer Goods",
        "keywords": ["hindustan unilever", "hul", "unilever india"]
    },
    {
        "name": "Wipro Limited",
        "symbol": "WIPRO.NS",
        "bse_symbol": "WIPRO.BO",
        "bse_code": "507685.BO",
        "sector": "Information Technology",
        "keywords": ["wipro", "azim premji"]
    },
    {
        "name": "Titan Company Limited",
        "symbol": "TITAN.NS",
        "bse_symbol": "TITAN.BO",
        "bse_code": "500114.BO",
        "sector": "Consumer Durables",
        "keywords": ["titan", "tanishq", "titan company"]
    },
    {
        "name": "Adani Enterprises Limited",
        "symbol": "ADANIENT.NS",
        "bse_symbol": "ADANIENT.BO",
        "bse_code": "512599.BO",
        "sector": "Metals & Mining / Conglomerate",
        "keywords": ["adani enterprises", "adani group", "gautam adani"]
    }
]

FINANCIAL_INSTITUTIONS = [
    {
        "name": "Reserve Bank of India (RBI)",
        "role": "Central Bank & Monetary Authority",
        "keywords": ["reserve bank of india", "rbi", "central bank", "shaktikanta das", "monetary policy committee", "mpc"]
    },
    {
        "name": "Securities and Exchange Board of India (SEBI)",
        "role": "Securities Market Regulator",
        "keywords": ["sebi", "securities and exchange board of india", "market regulator", "madhabi puri buch"]
    },
    {
        "name": "Ministry of Finance",
        "role": "Government Fiscal Policy",
        "keywords": ["finance ministry", "ministry of finance", "finmin", "nirmala sitharaman", "union budget"]
    },
    {
        "name": "Life Insurance Corporation of India (LIC)",
        "role": "State Institutional Investor",
        "keywords": ["lic", "life insurance corporation"]
    },
    {
        "name": "National Payments Corporation of India (NPCI)",
        "role": "Retail Payments & UPI Infrastructure",
        "keywords": ["npci", "national payments corporation", "upi payments"]
    }
]

MARKET_INDICES = [
    {
        "name": "NIFTY 50",
        "symbol": "^NSEI",
        "exchange": "NSE",
        "keywords": ["nifty 50", "nifty", "nifty fifty", "nse index"]
    },
    {
        "name": "S&P BSE SENSEX",
        "symbol": "^BSESN",
        "exchange": "BSE",
        "keywords": ["sensex", "bse sensex", "bombay stock exchange index", "sensex 30"]
    },
    {
        "name": "NIFTY BANK",
        "symbol": "^NSEBANK",
        "exchange": "NSE",
        "keywords": ["nifty bank", "bank nifty", "banking index"]
    },
    {
        "name": "NIFTY IT",
        "symbol": "^CNXIT",
        "exchange": "NSE",
        "keywords": ["nifty it", "it index", "tech index"]
    }
]

class CompanyEntityExtractor:
    """
    Extracts Indian companies, NSE/BSE stock symbols, regulators, and indices
    from financial texts with high recall and alias resolution.
    """

    def __init__(self):
        self.equities = INDIAN_EQUITY_ENTITIES
        self.institutions = FINANCIAL_INSTITUTIONS
        self.indices = MARKET_INDICES

    def extract_entities(self, text: str) -> Dict[str, Any]:
        """
        Extract all financial entities present in text.
        """
        if not text:
            return {
                "companies": [],
                "symbols": [],
                "institutions": [],
                "indices": [],
                "raw_tickers": []
            }

        norm_text = f" {text.lower()} "
        found_companies = []
        found_symbols: Set[str] = set()
        found_institutions = []
        found_indices = []

        # 1. Company Detection
        for item in self.equities:
            matched_kw = None
            for kw in item["keywords"]:
                # Word boundary search for precision
                pattern = r"(?:\b|_)" + re.escape(kw) + r"(?:\b|_)"
                if re.search(pattern, norm_text):
                    matched_kw = kw
                    break

            # Also check direct symbol mentions like $RELIANCE or RELIANCE.NS
            clean_sym = item["symbol"].split(".")[0].lower()
            if not matched_kw:
                sym_pattern = r"\$" + re.escape(clean_sym) + r"\b"
                if re.search(sym_pattern, norm_text):
                    matched_kw = f"${clean_sym}"

            if matched_kw:
                found_companies.append({
                    "name": item["name"],
                    "symbol": item["symbol"],
                    "bse_symbol": item["bse_symbol"],
                    "bse_code": item.get("bse_code"),
                    "sector": item["sector"],
                    "matched_keyword": matched_kw,
                    "confidence": 0.95 if len(matched_kw) > 3 else 0.85
                })
                found_symbols.add(item["symbol"])

        # 2. Financial Institutions Detection
        for inst in self.institutions:
            for kw in inst["keywords"]:
                pattern = r"(?:\b|_)" + re.escape(kw) + r"(?:\b|_)"
                if re.search(pattern, norm_text):
                    found_institutions.append({
                        "name": inst["name"],
                        "role": inst["role"],
                        "matched_keyword": kw
                    })
                    break

        # 3. Market Indices Detection
        for idx in self.indices:
            for kw in idx["keywords"]:
                pattern = r"(?:\b|_)" + re.escape(kw) + r"(?:\b|_)"
                if re.search(pattern, norm_text):
                    found_indices.append({
                        "name": idx["name"],
                        "symbol": idx["symbol"],
                        "exchange": idx["exchange"],
                        "matched_keyword": kw
                    })
                    found_symbols.add(idx["symbol"])
                    break

        # 4. Explicit NSE Ticker Regex matching ($TICKER or TICKER.NS)
        explicit_tickers = re.findall(r"\b([A-Z0-9]+)\.(?:NS|BO)\b", text)
        for t in explicit_tickers:
            found_symbols.add(f"{t}.NS")

        return {
            "companies": found_companies,
            "symbols": sorted(list(found_symbols)),
            "institutions": found_institutions,
            "indices": found_indices,
            "total_entities_detected": len(found_companies) + len(found_institutions) + len(found_indices)
        }

# Singleton instance
company_entity_extractor = CompanyEntityExtractor()
