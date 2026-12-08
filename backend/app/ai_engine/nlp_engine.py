"""
StockSense AI — Unified NLP Engine Orchestrator
Coordinates Sentiment Analysis (FinBERT), Entity Extraction, Event Classification,
and Factor Extraction, with bidirectional database persistence.
"""

import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from app.models.entities import NewsArticle, SentimentResult, DetectedEvent, NewsStockMapping, Stock
from app.ai_engine.sentiment import financial_sentiment_analyzer, FinancialSentimentAnalyzer
from app.ai_engine.entity_extractor import company_entity_extractor, CompanyEntityExtractor
from app.ai_engine.event_classifier import financial_event_classifier, FinancialEventClassifier
from app.ai_engine.factor_extractor import financial_factor_extractor, FinancialFactorExtractor

logger = logging.getLogger(__name__)

class StockSenseNLPEngine:
    """
    Unified AI & NLP pipeline orchestrating all financial natural language processing modules.
    """

    def __init__(
        self,
        sentiment_analyzer: Optional[FinancialSentimentAnalyzer] = None,
        entity_extractor: Optional[CompanyEntityExtractor] = None,
        event_classifier: Optional[FinancialEventClassifier] = None,
        factor_extractor: Optional[FinancialFactorExtractor] = None
    ):
        self.sentiment_analyzer = sentiment_analyzer or financial_sentiment_analyzer
        self.entity_extractor = entity_extractor or company_entity_extractor
        self.event_classifier = event_classifier or financial_event_classifier
        self.factor_extractor = factor_extractor or financial_factor_extractor

    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Execute full natural language processing across all 4 sub-engines for any arbitrary financial text.
        """
        sentiment = self.sentiment_analyzer.analyze_text(text)
        entities = self.entity_extractor.extract_entities(text)
        event = self.event_classifier.classify_event(text)
        factors = self.factor_extractor.extract_factors(text)

        return {
            "sentiment": sentiment,
            "entities": entities,
            "event": event,
            "factors": factors,
            "processed_at": datetime.now(timezone.utc).isoformat()
        }

    def process_article(self, title: str, summary: str, url: str = "") -> Dict[str, Any]:
        """
        Analyze a headline and summary together for holistic context.
        """
        full_text = f"{title}. {summary or ''}"
        return self.analyze_text(full_text)

    def process_and_persist(self, article_id: int, db: Session) -> Dict[str, Any]:
        """
        Analyze a persisted NewsArticle and store FinBERT sentiment and detected event records in database.
        """
        article = db.query(NewsArticle).filter(NewsArticle.id == article_id).first()
        if not article:
            raise ValueError(f"NewsArticle with ID {article_id} does not exist.")

        full_text = f"{article.title}. {article.summary or ''}"
        analysis = self.analyze_text(full_text)

        sentiment_data = analysis["sentiment"]
        event_data = analysis["event"]
        entities_data = analysis["entities"]

        # 1. Persist or Update SentimentResult
        existing_sentiment = db.query(SentimentResult).filter(
            SentimentResult.news_id == article.id
        ).first()

        if existing_sentiment:
            existing_sentiment.sentiment_label = sentiment_data["sentiment"]
            existing_sentiment.confidence_score = sentiment_data["confidence"]
            existing_sentiment.model_name = sentiment_data["model_name"]
            existing_sentiment.analysed_at = datetime.now(timezone.utc)
            sentiment_record = existing_sentiment
        else:
            sentiment_record = SentimentResult(
                news_id=article.id,
                sentiment_label=sentiment_data["sentiment"],
                confidence_score=sentiment_data["confidence"],
                model_name=sentiment_data["model_name"],
                analysed_at=datetime.now(timezone.utc)
            )
            db.add(sentiment_record)

        # 2. Persist or Update DetectedEvent
        existing_event = db.query(DetectedEvent).filter(
            DetectedEvent.news_id == article.id
        ).first()

        if existing_event:
            existing_event.event_category = event_data["primary_event"]
            existing_event.confidence_score = event_data["confidence"]
            existing_event.detected_at = datetime.now(timezone.utc)
            event_record = existing_event
        else:
            event_record = DetectedEvent(
                news_id=article.id,
                event_category=event_data["primary_event"],
                confidence_score=event_data["confidence"],
                detected_at=datetime.now(timezone.utc)
            )
            db.add(event_record)

        # 3. Associate Newly Discovered Ticker Symbols
        discovered_symbols = entities_data.get("symbols", [])
        for sym in discovered_symbols:
            stock = db.query(Stock).filter(Stock.symbol == sym).first()
            if stock:
                mapping_exists = db.query(NewsStockMapping).filter(
                    NewsStockMapping.news_id == article.id,
                    NewsStockMapping.stock_id == stock.id
                ).first()
                if not mapping_exists:
                    new_mapping = NewsStockMapping(
                        news_id=article.id,
                        stock_id=stock.id,
                        relevance_score=0.95
                    )
                    db.add(new_mapping)

        db.commit()
        db.refresh(sentiment_record)
        db.refresh(event_record)

        return {
            "status": "success",
            "article_id": article.id,
            "title": article.title,
            "sentiment": {
                "id": sentiment_record.id,
                "label": sentiment_record.sentiment_label,
                "confidence": sentiment_record.confidence_score,
                "model_name": sentiment_record.model_name
            },
            "event": {
                "id": event_record.id,
                "category": event_record.event_category,
                "confidence": event_record.confidence_score
            },
            "factors": analysis["factors"],
            "related_symbols": discovered_symbols
        }

    def batch_process_unprocessed(self, limit: int = 50, db: Session = None) -> Dict[str, Any]:
        """
        Scan database for news articles that lack sentiment or event annotations and process them.
        """
        if db is None:
            raise ValueError("Database session required for batch processing.")

        # Articles without sentiment results
        unprocessed_articles = db.query(NewsArticle).outerjoin(
            SentimentResult, NewsArticle.id == SentimentResult.news_id
        ).filter(SentimentResult.id.is_(None)).limit(limit).all()

        processed_count = 0
        results = []

        for article in unprocessed_articles:
            try:
                res = self.process_and_persist(article.id, db)
                results.append({
                    "article_id": article.id,
                    "title": article.title,
                    "sentiment": res["sentiment"]["label"],
                    "event": res["event"]["category"]
                })
                processed_count += 1
            except Exception as e:
                logger.error(f"Failed to process article ID {article.id}: {e}")

        return {
            "total_unprocessed_found": len(unprocessed_articles),
            "total_processed": processed_count,
            "items": results
        }

# Singleton instance
nlp_engine = StockSenseNLPEngine()
