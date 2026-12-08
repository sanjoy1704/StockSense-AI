from fastapi import APIRouter
from app.schemas.stock import MarketOverviewResponse
from app.services.market_data_service import market_data_service

router = APIRouter(prefix="/market", tags=["Market"])

@router.get("/overview", response_model=MarketOverviewResponse)
async def get_market_overview() -> MarketOverviewResponse:
    """
    Fetch market overview with major Indian indices (NIFTY 50, SENSEX, NIFTY BANK, NIFTY IT) via yfinance.
    """
    return market_data_service.get_market_overview()
