from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services.news_service import news_service
from app.providers.yfinance_provider import DEFAULT_INDIAN_UNIVERSE
from app.schemas.stock import NewsListResponse

router = APIRouter(prefix="/news", tags=["News"])

@router.get("", response_model=NewsListResponse)
async def get_market_news(
    symbol: Optional[str] = Query(None, description="Filter news by ticker symbol (e.g. RELIANCE.NS)"),
    limit: int = Query(50, ge=1, le=100),
    skip: int = Query(0, ge=0),
    db: Session = Depends(get_db)
) -> NewsListResponse:
    """
    Retrieve financial news articles persisted in the database.
    """
    data = news_service.get_persisted_news(db=db, symbol=symbol, limit=limit, skip=skip)
    return NewsListResponse(**data)

@router.get("/company/{symbol}", response_model=NewsListResponse)
async def get_news_for_company(
    symbol: str,
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
) -> NewsListResponse:
    """
    Retrieve news articles specifically mapped to a given company ticker symbol.
    """
    data = news_service.get_persisted_news(db=db, symbol=symbol, limit=limit)
    return NewsListResponse(**data)

@router.get("/{id}")
async def get_article_detail(
    id: int,
    db: Session = Depends(get_db)
):
    """
    Retrieve full metadata and content for a specific news article.
    """
    article = news_service.get_article_detail(article_id=id, db=db)
    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"News article with ID {id} was not found."
        )
    return article

@router.post("/ingest", status_code=status.HTTP_200_OK)
async def ingest_market_news(
    symbols: Optional[List[str]] = Query(None, description="Optional custom symbols to ingest"),
    db: Session = Depends(get_db)
):
    """
    Trigger news ingestion, normalization, SHA-256 deduplication, and symbol mapping.
    """
    target_symbols = symbols or [s["symbol"] for s in DEFAULT_INDIAN_UNIVERSE[:8]]
    summary = news_service.ingest_articles_for_symbols(symbols=target_symbols, db=db)
    return summary
