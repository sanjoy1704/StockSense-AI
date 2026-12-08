"""
StockSense AI — Financial Factor Extractor
Extracts factual financial numbers, metrics, currency units, and fundamental factors
strictly grounded in the source text without hallucination or numerical fabrication.
"""

import re
from typing import Dict, Any, List, Optional

# Regular expression patterns for Indian and International financial figures
CURRENCY_FIGURE_PATTERN = re.compile(
    r"(?:(?:₹|rs\.?|inr|\$|usd|€|eur)\s*[\d,]+(?:\.\d+)?\s*(?:crore|cr|lakh|bn|billion|mn|million|trillion|t)?|"
    r"[\d,]+(?:\.\d+)?\s*(?:crore|cr|lakh|bn|billion|mn|million)\s*(?:rupees|inr|usd|\$|rs)?)",
    re.IGNORECASE
)

PERCENTAGE_PATTERN = re.compile(
    r"[+-]?\d+(?:\.\d+)?%",
    re.IGNORECASE
)

class FinancialFactorExtractor:
    """
    Extracts structured factual factors from news and reports across 10 key financial dimensions.
    Enforces factual boundary: never predicts or invents numbers not present in source text.
    """

    def extract_factors(self, text: str) -> Dict[str, Any]:
        """
        Extract verified fundamental factors and numerical figures.
        """
        if not text or not text.strip():
            return {
                "factors": {},
                "numerical_figures": [],
                "percentages": [],
                "has_numerical_evidence": False,
                "disclaimer": "Facts are strictly derived from source text without model estimation."
            }

        # 1. Identify all explicit currency amounts and percentages in text
        currency_figures = [f.strip() for f in CURRENCY_FIGURE_PATTERN.findall(text)]
        percentages = [p.strip() for p in PERCENTAGE_PATTERN.findall(text)]

        sentences = re.split(r"(?<=[.!?])\s+", text.strip())

        # 10 factor buckets
        factors: Dict[str, List[Dict[str, Any]]] = {
            "revenue": [],
            "net_profit": [],
            "debt": [],
            "earnings": [],
            "margins": [],
            "business_expansion": [],
            "regulatory_risk": [],
            "interest_rate_exposure": [],
            "operational_risks": [],
            "management_developments": []
        }

        # Analyze each sentence for factors and grounding
        for sentence in sentences:
            s_lower = sentence.lower()

            # Revenue
            if any(k in s_lower for k in ["revenue", "turnover", "sales of", "topline"]):
                figures = [f for f in currency_figures if f.lower() in s_lower]
                factors["revenue"].append({
                    "evidence": sentence.strip(),
                    "extracted_figures": figures
                })

            # Net Profit
            if any(k in s_lower for k in ["net profit", "pat", "net loss", "bottomline", "profit after tax"]):
                figures = [f for f in currency_figures if f.lower() in s_lower]
                factors["net_profit"].append({
                    "evidence": sentence.strip(),
                    "extracted_figures": figures
                })

            # Debt & Leverage
            if any(k in s_lower for k in ["debt", "borrowing", "loan", "leverage", "npa", "insolvency"]):
                figures = [f for f in currency_figures if f.lower() in s_lower]
                factors["debt"].append({
                    "evidence": sentence.strip(),
                    "extracted_figures": figures
                })

            # Earnings & Dividends
            if any(k in s_lower for k in ["eps", "dividend", "per share", "earnings per share", "p/e"]):
                figures = [f for f in currency_figures if f.lower() in s_lower]
                factors["earnings"].append({
                    "evidence": sentence.strip(),
                    "extracted_figures": figures
                })

            # Margins
            if any(k in s_lower for k in ["margin", "ebitda margin", "operating margin", "gross margin"]):
                pcts = [p for p in percentages if p in sentence]
                factors["margins"].append({
                    "evidence": sentence.strip(),
                    "extracted_percentages": pcts
                })

            # Business Expansion
            if any(k in s_lower for k in ["capex", "expansion", "new plant", "facility", "invests", "hydrogen plant", "capacity"]):
                figures = [f for f in currency_figures if f.lower() in s_lower]
                factors["business_expansion"].append({
                    "evidence": sentence.strip(),
                    "extracted_figures": figures
                })

            # Regulatory Risk
            if any(k in s_lower for k in ["sebi", "penalty", "show cause", "investigation", "probe", "fine"]):
                factors["regulatory_risk"].append({
                    "evidence": sentence.strip(),
                    "extracted_figures": [f for f in currency_figures if f.lower() in s_lower]
                })

            # Interest Rate Exposure
            if any(k in s_lower for k in ["repo rate", "interest rate", "basis points", "bps", "cost of borrowing"]):
                factors["interest_rate_exposure"].append({
                    "evidence": sentence.strip(),
                    "extracted_figures": [f for f in currency_figures if f.lower() in s_lower]
                })

            # Operational Risks
            if any(k in s_lower for k in ["supply chain", "raw material", "input cost", "logistics", "inflation", "shutdown"]):
                factors["operational_risks"].append({
                    "evidence": sentence.strip()
                })

            # Management Developments
            if any(k in s_lower for k in ["ceo", "cfo", "managing director", "resigned", "appointed", "board of directors"]):
                factors["management_developments"].append({
                    "evidence": sentence.strip()
                })

        # Filter out empty factor categories
        active_factors = {k: v for k, v in factors.items() if len(v) > 0}

        return {
            "factors": active_factors,
            "numerical_figures": currency_figures[:10],
            "percentages": percentages[:10],
            "has_numerical_evidence": len(currency_figures) > 0 or len(percentages) > 0,
            "total_factors_extracted": sum(len(v) for v in active_factors.values()),
            "disclaimer": "All extracted figures are strictly taken from the original source text."
        }

# Singleton instance
financial_factor_extractor = FinancialFactorExtractor()
