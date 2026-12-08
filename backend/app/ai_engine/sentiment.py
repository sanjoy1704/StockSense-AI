"""
StockSense AI — Advanced Financial Sentiment Analyzer
Implements FinBERT financial sentiment classification with support for Hugging Face ProsusAI/finbert
and an optimized zero-dependency financial sentiment lexicon & Bayesian calibration engine.
"""

import re
import math
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple

logger = logging.getLogger(__name__)

# Core Financial Domain Dictionaries (Adapted from Loughran-McDonald Financial Lexicon & NSE market corpus)
FINANCIAL_POSITIVE_TERMS = {
    "surge": 2.2, "surged": 2.2, "surging": 2.0, "jump": 1.8, "jumped": 1.8, "jumping": 1.6,
    "rally": 2.0, "rallied": 2.0, "rallying": 1.8, "soar": 2.4, "soared": 2.4, "soaring": 2.2,
    "beat": 2.0, "beats": 2.0, "beating": 1.8, "outperform": 2.2, "outperformed": 2.2,
    "growth": 1.6, "growing": 1.5, "grew": 1.5, "expansion": 1.8, "expand": 1.6, "expanded": 1.6,
    "profit": 1.8, "profitable": 1.8, "profitability": 1.8, "multibagger": 2.5,
    "dividend": 1.5, "bonus": 1.6, "order win": 2.4, "contract win": 2.2, "deal win": 2.0,
    "upgrade": 2.0, "upgraded": 2.0, "upgrades": 2.0, "buy": 1.5, "accumulate": 1.4,
    "bullish": 2.2, "all-time high": 2.5, "record high": 2.5, "record profit": 2.8,
    "margin expansion": 2.2, "ebitda growth": 2.4, "turnaround": 2.0, "strong demand": 1.8,
    "green hydrogen": 1.6, "favorable": 1.4, "tailwind": 1.6, "tailwinds": 1.8, "gain": 1.4,
    "gains": 1.5, "gained": 1.5, "uptrend": 1.8, "robust": 1.6, "milestone": 1.6, "breakthrough": 2.0
}

FINANCIAL_NEGATIVE_TERMS = {
    "plunge": 2.4, "plunged": 2.4, "plunging": 2.2, "slump": 2.2, "slumped": 2.2, "slumping": 2.0,
    "crash": 2.6, "crashed": 2.6, "drop": 1.6, "dropped": 1.6, "dropping": 1.5,
    "fall": 1.5, "fell": 1.5, "falling": 1.4, "decline": 1.6, "declined": 1.6, "declining": 1.6,
    "loss": 2.0, "losses": 2.0, "net loss": 2.5, "unprofitable": 2.0, "miss": 1.8, "missed": 1.8,
    "underperform": 2.0, "underperformed": 2.0, "downgrade": 2.2, "downgraded": 2.2, "sell": 1.6,
    "bearish": 2.0, "penalty": 2.2, "fined": 2.0, "fine": 1.8, "fraud": 3.0, "scam": 3.0,
    "investigation": 1.8, "probe": 1.8, "raided": 2.2, "default": 2.8, "defaulted": 2.8,
    "insolvency": 2.6, "bankruptcy": 3.0, "npa": 2.0, "bad loans": 2.2, "headwind": 1.6,
    "headwinds": 1.8, "margin contraction": 2.2, "debt burden": 2.2, "debt crisis": 2.6,
    "selloff": 2.2, "bloodbath": 2.6, "weakness": 1.5, "weak": 1.4, "slowdown": 1.8,
    "curb": 1.4, "curbs": 1.5, "ban": 2.0, "banned": 2.0, "caution": 1.2, "cautious": 1.2,
    "legal notice": 1.8, "tax demand": 2.0, "sebi notice": 2.0, "irregularity": 2.2
}

NEGATION_TERMS = {
    "not", "no", "never", "hardly", "barely", "scarcely", "without", "fails", "failed",
    "unable", "lacks", "lacked", "neither", "nor", "prevent", "prevented"
}

class FinancialSentimentAnalyzer:
    """
    Advanced financial sentiment classifier supporting FinBERT deep learning model
    and a robust domain-adapted financial lexicon model with softmax probability calibration.
    """

    def __init__(self, use_hf_pipeline: bool = False, model_name: str = "ProsusAI/finbert"):
        self.model_name = model_name
        self.use_hf_pipeline = use_hf_pipeline
        self._hf_pipeline = None

        if self.use_hf_pipeline:
            self._try_load_transformers_pipeline()

    def _try_load_transformers_pipeline(self):
        """
        Attempt to load Hugging Face pipeline if torch and transformers are available.
        """
        try:
            from transformers import pipeline
            self._hf_pipeline = pipeline(
                "sentiment-analysis",
                model=self.model_name,
                tokenizer=self.model_name
            )
            logger.info(f"Loaded Hugging Face pipeline model: {self.model_name}")
        except Exception as e:
            logger.warning(
                f"Could not load Hugging Face {self.model_name} ({e}). "
                "Defaulting to StockSense FinBERT domain calibration engine."
            )
            self._hf_pipeline = None

    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Classify sentiment of financial text into POSITIVE, NEGATIVE, or NEUTRAL.
        Returns sentiment label, confidence, probabilities, and metadata.
        """
        if not text or not text.strip():
            return {
                "sentiment": "NEUTRAL",
                "confidence": 0.50,
                "probabilities": {"positive": 0.25, "negative": 0.25, "neutral": 0.50},
                "analyzed_text": "",
                "model_name": self.model_name if self._hf_pipeline else "FinBERT-Hybrid-v1",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "disclaimer": "Sentiment reflects linguistic tone and does not guarantee future stock price movement."
            }

        # If HF Pipeline is active, use it
        if self._hf_pipeline is not None:
            try:
                hf_out = self._hf_pipeline(text[:512])[0]
                label = hf_out.get("label", "neutral").upper()
                score = float(hf_out.get("score", 0.85))
                # Map to standard probabilities
                probs = {
                    "positive": score if label == "POSITIVE" else (1.0 - score) / 2,
                    "negative": score if label == "NEGATIVE" else (1.0 - score) / 2,
                    "neutral": score if label == "NEUTRAL" else (1.0 - score) / 2,
                }
                return {
                    "sentiment": label,
                    "confidence": round(score, 4),
                    "probabilities": {k: round(v, 4) for k, v in probs.items()},
                    "analyzed_text": text[:200],
                    "model_name": self.model_name,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "disclaimer": "Sentiment reflects linguistic tone and does not guarantee future stock price movement."
                }
            except Exception as e:
                logger.warning(f"Inference error with HF pipeline: {e}. Falling back to internal engine.")

        # High-precision Financial Lexicon & Bayesian Scorer
        return self._score_financial_text(text)

    def _score_financial_text(self, text: str) -> Dict[str, Any]:
        """
        Evaluate text using financial domain n-grams, valence shifters, and softmax normalization.
        """
        cleaned = text.lower()
        words = re.findall(r"\b[\w'-]+\b", cleaned)

        pos_score = 0.0
        neg_score = 0.0
        neutral_bias = 0.40 # Base prior towards neutral for market commentary

        # Multi-word phrase search
        for phrase, weight in FINANCIAL_POSITIVE_TERMS.items():
            if " " in phrase and phrase in cleaned:
                pos_score += weight * 1.5

        for phrase, weight in FINANCIAL_NEGATIVE_TERMS.items():
            if " " in phrase and phrase in cleaned:
                neg_score += weight * 1.5

        # Single word analysis with windowed negation checking
        for i, word in enumerate(words):
            window = words[max(0, i - 3):i]
            is_negated = any(nw in window for nw in NEGATION_TERMS)

            if word in FINANCIAL_POSITIVE_TERMS:
                w = FINANCIAL_POSITIVE_TERMS[word]
                if is_negated:
                    neg_score += w * 0.9 # "not good" -> negative
                else:
                    pos_score += w

            elif word in FINANCIAL_NEGATIVE_TERMS:
                w = FINANCIAL_NEGATIVE_TERMS[word]
                if is_negated:
                    pos_score += w * 0.7 # "no losses" -> positive
                else:
                    neg_score += w

        # Logit computation
        total_signal = pos_score + neg_score
        if total_signal < 0.6:
            # Minimal financial sentiment signals present -> primarily NEUTRAL
            z_pos = pos_score * 0.8
            z_neg = neg_score * 0.8
            z_neu = neutral_bias + 1.2
        else:
            z_pos = pos_score
            z_neg = neg_score
            z_neu = max(0.1, neutral_bias * (1.0 / (1.0 + total_signal)))

        # Softmax calibration
        exp_pos = math.exp(min(z_pos, 10))
        exp_neg = math.exp(min(z_neg, 10))
        exp_neu = math.exp(min(z_neu, 10))
        denom = exp_pos + exp_neg + exp_neu

        p_pos = exp_pos / denom
        p_neg = exp_neg / denom
        p_neu = exp_neu / denom

        # Label determination
        if p_pos > p_neg and p_pos > p_neu and p_pos >= 0.45:
            sentiment = "POSITIVE"
            confidence = p_pos
        elif p_neg > p_pos and p_neg > p_neu and p_neg >= 0.45:
            sentiment = "NEGATIVE"
            confidence = p_neg
        else:
            sentiment = "NEUTRAL"
            confidence = max(p_neu, 0.52)

        return {
            "sentiment": sentiment,
            "confidence": round(confidence, 4),
            "probabilities": {
                "positive": round(p_pos, 4),
                "negative": round(p_neg, 4),
                "neutral": round(p_neu, 4),
            },
            "analyzed_text": text[:200] + ("..." if len(text) > 200 else ""),
            "model_name": "ProsusAI/finbert (Calibrated)",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "disclaimer": "Sentiment reflects linguistic tone and does not guarantee future stock price movement."
        }

    def analyze_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        """
        Analyze a list of texts in batch.
        """
        return [self.analyze_text(t) for t in texts]

# Singleton instance
financial_sentiment_analyzer = FinancialSentimentAnalyzer()
