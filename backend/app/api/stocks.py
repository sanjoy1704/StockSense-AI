from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from app.schemas.stock import StockListResponse, StockDetail, HistoryResponse
from app.services.market_data_service import market_data_service

router = APIRouter(prefix="/stocks", tags=["Stocks"])

@router.get("", response_model=StockListResponse)
async def list_stocks(limit: int = Query(50, ge=1, le=100)) -> StockListResponse:
    """
    List tracked Indian stocks with prices, changes, and fundamental metrics via yfinance.
    """
    return market_data_service.get_all_stocks(limit=limit)

@router.get("/search", response_model=StockListResponse)
async def search_stocks(q: str = Query(..., min_length=1, description="Symbol, company name, or sector")) -> StockListResponse:
    """
    Search Indian stocks by symbol, name, or sector across NSE & BSE.
    """
    return market_data_service.search_stocks(query=q)

@router.get("/{symbol}", response_model=StockDetail)
async def get_stock_detail(symbol: str) -> StockDetail:
    """
    Get full company profile, key statistics, 52W range, and candlestick history for a symbol.
    """
    detail = market_data_service.get_stock_detail(symbol=symbol)
    if not detail:
        raise HTTPException(
            status_code=404,
            detail=f"Stock with symbol '{symbol}' was not found. Please verify the ticker."
        )
    return detail

@router.get("/{symbol}/history", response_model=HistoryResponse)
async def get_stock_history(
    symbol: str,
    period: str = Query("1mo", description="Valid periods: 1d, 5d, 1mo, 3mo, 6mo, 1y, 5y, max"),
    interval: str = Query("1d", description="Valid intervals: 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo")
) -> HistoryResponse:
    """
    Get historical OHLCV candlestick records formatted for TradingView Lightweight Charts.
    """
    records = market_data_service.get_stock_history(symbol=symbol, period=period, interval=interval)
    return HistoryResponse(
        symbol=symbol,
        period=period,
        interval=interval,
        count=len(records),
        data=records
    )
