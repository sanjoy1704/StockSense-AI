"""
StockSense AI — Financial Event Classifier
Classifies financial news stories and corporate disclosures into 15 domain categories
relevant to the Indian stock market.
"""

import re
from typing import Dict, Any, List, Tuple

# All 15 required domain financial event categories and their trigger keyword rules
FINANCIAL_EVENT_RULES: Dict[str, Dict[str, Any]] = {
    "Earnings results": {
        "keywords": [
            "q1 results", "q2 results", "q3 results", "q4 results", "quarterly results",
            "net profit", "financial results", "earnings beat", "earnings miss",
            "ebitda", "operating profit", "quarterly profit", "audited results",
            "financial performance", "pat jumps", "pat falls", "quarter ended"
        ],
        "weight": 2.2,
        "description": "Quarterly or annual corporate earnings disclosure"
    },
    "Revenue growth": {
        "keywords": [
            "revenue growth", "revenue expansion", "revenue rose", "revenue grew", "revenue jumps",
            "topline growth", "sales surge", "turnover increases", "record revenue", "sales beat",
            "double-digit revenue", "revenue up", "revenue surged", "strong sales", "revenue increase"
        ],
        "weight": 2.2,
        "description": "Significant positive expansion in company revenue or sales turnover"
    },
    "Profit decline": {
        "keywords": [
            "profit falls", "profit drops", "profit declines", "profit plunges",
            "net loss", "loss widens", "loss narrows", "slumps to loss",
            "bottomline drops", "margin erosion", "margin squeeze", "losses deepen"
        ],
        "weight": 2.2,
        "description": "Contraction in net profit, widening losses, or margin compression"
    },
    "Merger and acquisition": {
        "keywords": [
            "acquisition", "acquires", "merger", "stake buy", "stake sale",
            "buyout", "takeover", "amalgamation", "joint venture", "consolidation",
            "buys controlling stake", "strategic investment", "divestment"
        ],
        "weight": 2.4,
        "description": "Corporate mergers, buyouts, stake purchases, and acquisitions"
    },
    "Regulatory changes": {
        "keywords": [
            "sebi", "regulatory compliance", "market watchdog", "regulator mandates",
            "new norms", "sebi order", "compliance circular", "licence approved",
            "licence revoked", "cci approval", "competition commission", "regulatory approval"
        ],
        "weight": 2.1,
        "description": "Orders, circulars, or compliance actions by regulatory authorities like SEBI or CCI"
    },
    "RBI policy": {
        "keywords": [
            "rbi", "reserve bank of india", "mpc", "monetary policy committee",
            "repo rate", "reverse repo", "crr", "shaktikanta das", "policy stance",
            "bank rate", "liquidity infusion", "statutory liquidity ratio"
        ],
        "weight": 2.5,
        "description": "Monetary policy, interest rate decisions, or guidelines by the Reserve Bank of India"
    },
    "Interest-rate changes": {
        "keywords": [
            "rate cut", "rate hike", "basis points", "bps hike", "bps cut",
            "borrowing costs", "lending rates", "mclr", "yield surge", "treasury yields",
            "interest rate hike", "interest rate cut"
        ],
        "weight": 2.2,
        "description": "Fluctuations in benchmark interest rates, repo rate, or bank lending rates"
    },
    "Government policy": {
        "keywords": [
            "union budget", "government policy", "ministry of finance", "cabinet approves",
            "pli scheme", "production linked incentive", "import duty", "export duty",
            "gst council", "subsidy", "disinvestment", "fiscal deficit"
        ],
        "weight": 2.0,
        "description": "Central or state government policies, Union Budget directives, or tax duties"
    },
    "Corporate expansion": {
        "keywords": [
            "capex", "capacity expansion", "new plant", "new facility", "greenfield project",
            "expansion plan", "invests rs", "expansion drive", "global rollout",
            "manufacturing unit", "gigafactory", "green hydrogen expansion", "new market entry"
        ],
        "weight": 2.1,
        "description": "Capital expenditure, factory openings, capacity enhancements, and scaling initiatives"
    },
    "Debt and financial distress": {
        "keywords": [
            "debt default", "debt restructuring", "nclt", "insolvency", "bankruptcy",
            "credit rating downgrade", "delayed repayment", "liquidity crisis",
            "stressed assets", "npa rise", "loan writeoff", "financial distress"
        ],
        "weight": 2.4,
        "description": "Default risks, high leverage, credit rating downgrades, or insolvency proceedings"
    },
    "Management changes": {
        "keywords": [
            "ceo resigns", "ceo appointed", "managing director", "cfo resignation",
            "cfo steps down", "board restructuring", "board of directors",
            "succession plan", "new chairman", "executive change", "leadership transition"
        ],
        "weight": 2.2,
        "description": "Resignations, appointments, and transitions in executive leadership or Board"
    },
    "Legal issues": {
        "keywords": [
            "lawsuit", "legal battle", "supreme court", "high court", "tribunal",
            "litigation", "stay order", "patent infringement", "fraud charges",
            "tax demand notice", "enforcement directorate", "cbi probe"
        ],
        "weight": 2.2,
        "description": "Court proceedings, litigation, lawsuits, or enforcement investigations"
    },
    "Product launches": {
        "keywords": [
            "product launch", "unveils", "introduces new", "launches 5g", "new offering",
            "rollout of", "launches electric vehicle", "ev launch", "ai platform",
            "commercial debut", "next-generation platform"
        ],
        "weight": 1.9,
        "description": "Debuts of new commercial products, vehicles, technology platforms, or services"
    },
    "Dividend announcements": {
        "keywords": [
            "dividend", "interim dividend", "final dividend", "special dividend",
            "bonus issue", "stock split", "record date for dividend", "dividend payout",
            "share buyback", "buyback offer"
        ],
        "weight": 2.3,
        "description": "Dividend declarations, bonus shares, stock splits, or share repurchase programs"
    }
}

DEFAULT_EVENT_CATEGORY = "Other financial events"

class FinancialEventClassifier:
    """
    Classifies Indian financial news, announcements, and headlines into domain event categories.
    """

    def __init__(self):
        self.rules = FINANCIAL_EVENT_RULES

    def classify_event(self, text: str) -> Dict[str, Any]:
        """
        Identify primary and secondary financial event categories from text.
        """
        if not text or not text.strip():
            return {
                "primary_event": DEFAULT_EVENT_CATEGORY,
                "secondary_events": [],
                "confidence": 0.50,
                "detected_triggers": [],
                "description": "General market news with no specific event category matched."
            }

        norm_text = text.lower()
        scored_events: List[Tuple[str, float, List[str], str]] = []

        for category, info in self.rules.items():
            score = 0.0
            triggers = []
            for kw in info["keywords"]:
                if kw in norm_text:
                    triggers.append(kw)
                    # Multi-word triggers get bonus weight
                    kw_weight = info["weight"] * (1.2 if " " in kw else 1.0)
                    score += kw_weight

            if score > 0:
                scored_events.append((category, score, triggers, info["description"]))

        if not scored_events:
            return {
                "primary_event": DEFAULT_EVENT_CATEGORY,
                "secondary_events": [],
                "confidence": 0.55,
                "detected_triggers": [],
                "description": "General market news and macroeconomic commentary."
            }

        # Sort by highest score
        scored_events.sort(key=lambda x: x[1], reverse=True)
        top_cat, top_score, top_triggers, top_desc = scored_events[0]

        # Calculate confidence bounded between 0.60 and 0.98
        confidence = min(0.98, 0.60 + (len(top_triggers) * 0.10) + (top_score * 0.05))

        # Secondary events (if other categories also matched with at least 50% score)
        secondary = [
            cat for cat, s, _, _ in scored_events[1:3]
            if s >= top_score * 0.45
        ]

        return {
            "primary_event": top_cat,
            "secondary_events": secondary,
            "confidence": round(confidence, 4),
            "detected_triggers": top_triggers[:5],
            "description": top_desc
        }

# Singleton instance
financial_event_classifier = FinancialEventClassifier()
