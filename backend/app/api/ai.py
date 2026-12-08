"""
StockSense AI — AI & NLP Engine API Router
Provides endpoints for FinBERT sentiment analysis, entity extraction, event classification,
and factor extraction.
"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database.session import get_db
from app.ai_engine.nlp_engine import nlp_engine
from app.ai_engine.event_classifier import FINANCIAL_EVENT_RULES
from app.models.entities import SentimentResult, DetectedEvent, NewsArticle

router = APIRouter(prefix="/ai", tags=["AI Engine"])

class AnalyzeTextRequest(BaseModel):
    text: str = Field(..., min_length=3, max_length=10000, description="Financial text, disclosure, or headline to analyze")

@router.post("/analyze-text")
async def analyze_financial_text(request: AnalyzeTextRequest):
    """
    Run full multi-task NLP analysis on raw financial text:
    - FinBERT Financial Sentiment Analysis
    - Indian Company & Regulatory Entity Extraction
    - 15-Category Financial Event Classification
    - Factual Financial Factor Extraction
    """
    result = nlp_engine.analyze_text(request.text)
    return result

@router.post("/process-article/{article_id}")
async def process_article_nlp(
    article_id: int,
    db: Session = Depends(get_db)
):
    """
    Execute AI pipeline on a persisted news article and store sentiment and event records in database.
    """
    try:
        res = nlp_engine.process_and_persist(article_id=article_id, db=db)
        return res
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"NLP processing failed: {str(e)}"
        )

@router.post("/process-all-unprocessed")
async def process_all_unprocessed_news(
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Batch process articles currently in the database that lack sentiment or event annotations.
    """
    res = nlp_engine.batch_process_unprocessed(limit=limit, db=db)
    return res

@router.get("/events")
async def get_supported_event_categories():
    """
    Retrieve all 15 financial event categories, weights, and descriptions supported by the classifier.
    """
    categories = []
    for cat_name, info in FINANCIAL_EVENT_RULES.items():
        categories.append({
            "category": cat_name,
            "description": info["description"],
            "sample_triggers": info["keywords"][:5]
        })
    categories.append({
        "category": "Other financial events",
        "description": "General market news, macroeconomic summaries, and unclassified developments",
        "sample_triggers": []
    })
    return {
        "total_categories": len(categories),
        "categories": categories
    }

@router.get("/sentiment-summary")
async def get_sentiment_summary(db: Session = Depends(get_db)):
    """
    Get macro distribution of FinBERT sentiment across all analysed Indian market news articles.
    """
    counts = db.query(
        SentimentResult.sentiment_label,
        func.count(SentimentResult.id)
    ).group_by(SentimentResult.sentiment_label).all()

    distribution = {"POSITIVE": 0, "NEGATIVE": 0, "NEUTRAL": 0}
    total = 0
    for label, count in counts:
        if label in distribution:
            distribution[label] = count
            total += count

    percentages = {}
    for label, count in distribution.items():
        percentages[label] = round((count / total * 100), 1) if total > 0 else 0.0

    return {
        "total_analyzed": total,
        "counts": distribution,
        "percentages": percentages,
        "model": "ProsusAI/finbert (Calibrated)",
        "disclaimer": "Linguistic sentiment analysis does not imply investment return guarantees."
    }
