from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.entities import User, Watchlist, Stock
from app.schemas.stock import WatchlistCreate, WatchlistResponse, WatchlistListResponse
from app.core.security import get_current_user
from app.providers.yfinance_provider import yfinance_provider

router = APIRouter(prefix="/watchlist", tags=["Watchlist"])

@router.get("", response_model=WatchlistListResponse)
async def get_user_watchlist(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retrieve user's saved stock watchlist with real-time/cached market quotes.
    """
    items = db.query(Watchlist).filter(Watchlist.user_id == current_user.id).order_by(Watchlist.added_at.desc()).all()
    
    response_items = []
    for item in items:
        quote = yfinance_provider.get_quote(item.symbol)
        response_items.append(
            WatchlistResponse(
                id=item.id,
                symbol=item.symbol,
                added_at=item.added_at,
                notes=item.notes,
                price=quote.get("price"),
                change=quote.get("change"),
                percent_change=quote.get("percent_change")
            )
        )

    return WatchlistListResponse(
        total=len(response_items),
        items=response_items
    )

@router.post("", response_model=WatchlistResponse, status_code=status.HTTP_201_CREATED)
async def add_to_watchlist(
    item_in: WatchlistCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add an Indian stock symbol to user's personal watchlist.
    """
    norm_symbol = yfinance_provider.normalize_symbol(item_in.symbol)

    # Check if already in watchlist
    existing = db.query(Watchlist).filter(
        Watchlist.user_id == current_user.id,
        Watchlist.symbol == norm_symbol
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Security '{norm_symbol}' is already in your watchlist."
        )

    # Check if stock exists in stocks table, create if not present
    stock_record = db.query(Stock).filter(Stock.symbol == norm_symbol).first()
    if not stock_record:
        stock_detail = yfinance_provider.get_stock_detail(norm_symbol)
        stock_record = Stock(
            symbol=norm_symbol,
            name=stock_detail.get("name", norm_symbol),
            exchange=stock_detail.get("exchange", "NSE"),
            sector=stock_detail.get("sector", "Equities"),
            description=stock_detail.get("description", "")
        )
        db.add(stock_record)
        db.commit()
        db.refresh(stock_record)

    new_item = Watchlist(
        user_id=current_user.id,
        stock_id=stock_record.id,
        symbol=norm_symbol,
        notes=item_in.notes
    )
    db.add(new_item)
    db.commit()
    db.refresh(new_item)

    quote = yfinance_provider.get_quote(norm_symbol)
    return WatchlistResponse(
        id=new_item.id,
        symbol=new_item.symbol,
        added_at=new_item.added_at,
        notes=new_item.notes,
        price=quote.get("price"),
        change=quote.get("change"),
        percent_change=quote.get("percent_change")
    )

@router.delete("/{symbol_or_id}")
async def remove_from_watchlist(
    symbol_or_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Remove a stock from user's watchlist by ID or ticker symbol.
    """
    query = db.query(Watchlist).filter(Watchlist.user_id == current_user.id)
    if symbol_or_id.isdigit():
        item = query.filter(Watchlist.id == int(symbol_or_id)).first()
    else:
        norm = yfinance_provider.normalize_symbol(symbol_or_id)
        item = query.filter(Watchlist.symbol == norm).first()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Watchlist item '{symbol_or_id}' not found."
        )

    db.delete(item)
    db.commit()
    return {"status": "success", "message": f"Removed from watchlist."}
