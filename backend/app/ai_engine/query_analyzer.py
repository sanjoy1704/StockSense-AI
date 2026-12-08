"""
StockSense AI — Financial Query Analyzer & Intent Classifier
Parses natural language user queries to resolve target Indian equity symbols,
detect query intent (Specific, Comparison, Sector, Macro, Valuation), and form execution plans.
"""

import re
from typing import Dict, Any, List, Optional
from app.ai_engine.entity_extractor import company_entity_extractor

# Conversational / Greeting Patterns
GREETING_REGEX = re.compile(
    r"^(hi|hello|hey|greetings|good\s*(morning|afternoon|evening)|namaste|who\s+are\s+you|what\s+can\s+you\s+do|how\s+can\s+you\s+help|what\s+is\s+stocksense|help|start|capabilities|features|thanks|thank\s+you|ok|okay|bye|goodbye)\b",
    re.IGNORECASE
)

PRICE_QUERY_REGEX = re.compile(
    r"(share\s*price|stock\s*price|current\s*price|current\s*value|how\s*much\s*is|trading\s*at|quote|\bprice\b|\btrading\b|\bvaluation\b|\bpe\s*ratio\b|\b52\s*week\b)",
    re.IGNORECASE
)

SUMMARY_QUERY_REGEX = re.compile(
    r"(summar|digest|overview|brief|news|headline|what\s*happened|what\s*is\s*happening|latest|update)",
    re.IGNORECASE
)

# Domain Sector Keyword Rules
SECTOR_KEYWORDS = {
    "Banking & Financial": ["banking", "bank stocks", "private banks", "psu banks", "npa", "credit growth"],
    "Information Technology": ["it sector", "tech stocks", "software exporters", "it earnings", "it rally"],
    "Automotive": ["auto sector", "ev stocks", "vehicle sales", "passenger vehicles", "commercial vehicles"],
    "Pharmaceuticals": ["pharma", "pharmaceuticals", "usfda", "generic drugs", "healthcare"],
    "Fast Moving Consumer Goods": ["fmcg", "consumer goods", "rural consumption", "staples"],
    "Energy & Telecom": ["energy sector", "telecom", "green hydrogen", "oil and gas", "refining"]
}

class FinancialQueryAnalyzer:
    """
    Classifies user intent and resolves target company symbols across NSE and BSE.
    """

    def analyze_query(self, query: str, explicit_symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Analyze a financial question and generate a structured retrieval & execution plan.
        """
        if not query or not query.strip():
            return {
                "raw_query": "",
                "intent": "GENERAL_MARKET",
                "primary_symbol": explicit_symbol,
                "all_symbols": [explicit_symbol] if explicit_symbol else [],
                "is_comparison": False,
                "requires_market_data": False,
                "sector": None
            }

        cleaned = query.strip()
        lower = cleaned.lower()

        # 1. Entity Extraction
        entities = company_entity_extractor.extract_entities(cleaned)
        symbols = list(entities["symbols"])

        if explicit_symbol and explicit_symbol not in symbols:
            symbols.insert(0, explicit_symbol)

        # 2. Check Comparison Intent
        is_comparison = False
        if len(symbols) >= 2 or any(k in lower for k in ["compare", " vs ", "versus", "better than", "difference between"]):
            is_comparison = True

        # 3. Check Sector Thematic Intent
        matched_sector = None
        for sec, kw_list in SECTOR_KEYWORDS.items():
            if any(kw in lower for kw in kw_list):
                matched_sector = sec
                break

        # 4. Check Macro / Policy Intent
        is_macro = any(k in lower for k in [
            "rbi", "repo rate", "interest rate", "monetary policy", "mpc", "inflation",
            "budget", "union budget", "fiscal deficit", "gdp", "sebi norms"
        ])

        # 5. Check Financial Valuation / Metrics Intent
        is_metrics = any(k in lower for k in [
            "p/e", "pe ratio", "52-week", "52 week", "high and low", "dividend yield",
            "eps", "market cap", "valuation", "balance sheet", "debt to equity"
        ])

        # 6. Check Conversational / Greeting Intent
        is_greeting = bool(GREETING_REGEX.search(cleaned)) and len(symbols) == 0

        # 7. Check Price / Quote Query
        is_price_query = bool(PRICE_QUERY_REGEX.search(lower)) and len(symbols) > 0

        # 8. Check News / Summary Query
        is_summary_query = bool(SUMMARY_QUERY_REGEX.search(lower))

        # 9. Determine Primary Intent
        if is_greeting:
            intent = "CONVERSATIONAL"
        elif is_comparison:
            intent = "COMPANY_COMPARISON"
        elif is_macro:
            intent = "MACRO_POLICY"
        elif matched_sector and len(symbols) == 0:
            intent = "SECTOR_THEMATIC"
        elif is_metrics and len(symbols) > 0:
            intent = "FINANCIAL_METRICS"
        elif is_price_query:
            intent = "STOCK_PRICE"
        elif is_summary_query and len(symbols) == 0:
            intent = "NEWS_SUMMARY"
        elif len(symbols) > 0:
            intent = "COMPANY_SPECIFIC"
        else:
            intent = "GENERAL_MARKET"

        primary_symbol = symbols[0] if symbols else None
        requires_market_data = (len(symbols) > 0) or is_comparison or is_metrics or is_price_query

        return {
            "raw_query": cleaned,
            "intent": intent,
            "primary_symbol": primary_symbol,
            "all_symbols": symbols,
            "is_comparison": is_comparison,
            "requires_market_data": requires_market_data,
            "matched_companies": [c["name"] for c in entities.get("companies", [])],
            "matched_institutions": [inst["name"] for inst in entities.get("institutions", [])],
            "matched_indices": [idx["symbol"] for idx in entities.get("indices", [])],
            "sector": matched_sector
        }

# Singleton instance
financial_query_analyzer = FinancialQueryAnalyzer()
