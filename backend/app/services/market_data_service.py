"""
Market Data Service Layer
Mediates between the API controllers and the Yahoo Finance provider.
Ensures separation of concerns, data validation, DB candle timestamp persistence, and business logic abstraction.
"""

import logging
from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Dict, Any, List, Optional
from app.providers.yfinance_provider import yfinance_provider
from app.database.session import SessionLocal
from app.models.entities import Stock, StockPrice

logger = logging.getLogger(__name__)
IST = ZoneInfo("Asia/Kolkata")


class MarketDataService:
    def __init__(self):
        self.provider = yfinance_provider

    def _parse_candle_ist(self, time_val: Any) -> Optional[datetime]:
        try:
            if isinstance(time_val, (int, float)):
                return datetime.fromtimestamp(int(time_val), tz=IST)
            if isinstance(time_val, str):
                if time_val.isdigit():
                    return datetime.fromtimestamp(int(time_val), tz=IST)
                if len(time_val) == 10:
                    return datetime.strptime(time_val, "%Y-%m-%d").replace(hour=15, minute=30, second=0, tzinfo=IST)
                parsed = datetime.fromisoformat(time_val.replace("Z", "+00:00"))
                return parsed.replace(tzinfo=IST) if parsed.tzinfo is None else parsed.astimezone(IST)
        except Exception:
            return None
        return None

    def persist_candles_to_db(
        self,
        symbol: str,
        records: List[Dict[str, Any]],
        stock_meta: Optional[Dict[str, Any]] = None,
        source: str = "yfinance"
    ) -> int:
        """
        Persist candlestick OHLCV points with exact IST date+time into `stock_prices`.
        Returns the count of newly inserted timestamp rows.
        """
        if not records or SessionLocal is None:
            return 0

        norm_sym = self.provider.normalize_symbol(symbol)
        db = SessionLocal()
        inserted = 0
        try:
            stock = db.query(Stock).filter(Stock.symbol == norm_sym).first()
            if not stock:
                meta = stock_meta or self.provider._get_fallback_info(norm_sym)
                stock = Stock(
                    symbol=norm_sym,
                    name=meta.get("name", norm_sym),
                    exchange=meta.get("exchange", "NSE"),
                    sector=meta.get("sector", "Equities"),
                    industry=meta.get("industry", ""),
                    description=meta.get("description", "")
                )
                db.add(stock)
                db.flush()

            parsed_points: List[tuple[int, datetime, Dict[str, Any]]] = []
            for rec in records:
                dt_ist = self._parse_candle_ist(rec.get("time"))
                if dt_ist is None:
                    continue
                parsed_points.append((int(dt_ist.timestamp()), dt_ist, rec))

            if not parsed_points:
                return 0

            existing_rows = db.query(StockPrice.timestamp).filter(
                StockPrice.stock_id == stock.id
            ).all()
            existing_epochs = set()
            for (ts_row,) in existing_rows:
                if ts_row is None:
                    continue
                ts_ist = ts_row.replace(tzinfo=IST) if ts_row.tzinfo is None else ts_row.astimezone(IST)
                existing_epochs.add(int(ts_ist.timestamp()))

            new_rows = []
            for epoch, dt_ist, rec in parsed_points:
                if epoch in existing_epochs:
                    continue
                existing_epochs.add(epoch)
                new_rows.append(
                    StockPrice(
                        stock_id=stock.id,
                        timestamp=dt_ist.replace(tzinfo=None),
                        open=float(rec.get("open", 0.0)),
                        high=float(rec.get("high", 0.0)),
                        low=float(rec.get("low", 0.0)),
                        close=float(rec.get("close", 0.0)),
                        volume=int(rec.get("volume", 0) or 0),
                        source=source
                    )
                )

            if new_rows:
                db.add_all(new_rows)
                db.commit()
                inserted = len(new_rows)
            else:
                db.commit()
        except Exception as e:
            db.rollback()
            logger.warning(f"Failed persisting candles to DB for {norm_sym}: {e}")
        finally:
            db.close()

        return inserted

    def get_market_overview(self) -> Dict[str, Any]:
        return self.provider.get_market_overview()

    def get_all_stocks(self, limit: int = 50) -> Dict[str, Any]:
        stocks = self.provider.get_tracked_universe(limit=limit)
        return {
            "total": len(stocks),
            "count": len(stocks),
            "data_source": "Yahoo Finance (NSE / BSE Provider Layer)",
            "is_demo": all(s.get("is_demo", False) for s in stocks),
            "stocks": stocks
        }

    def search_stocks(self, query: str) -> Dict[str, Any]:
        results = self.provider.search_stocks(query=query)
        return {
            "total": len(results),
            "count": len(results),
            "data_source": "Yahoo Finance (NSE / BSE Provider Layer)",
            "is_demo": all(s.get("is_demo", False) for s in results),
            "stocks": results
        }

    def get_stock_detail(self, symbol: str) -> Optional[Dict[str, Any]]:
        detail = self.provider.get_stock_detail(symbol=symbol)
        if detail and detail.get("history"):
            src = "offline_fallback" if detail.get("is_demo") else "yfinance"
            self.persist_candles_to_db(symbol, detail["history"], stock_meta=detail, source=src)
        return detail

    def get_stock_history(self, symbol: str, period: str = "1mo", interval: str = "1d") -> List[Dict[str, Any]]:
        records = self.provider.get_history(symbol=symbol, period=period, interval=interval)
        if records:
            self.persist_candles_to_db(symbol, records, source=f"yfinance:{period}:{interval}")
        return records

    def get_news(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        articles = self.provider.get_news(symbol=symbol)
        return {
            "total": len(articles),
            "data_source": "Yahoo Finance News Provider",
            "is_demo": all(a.get("is_demo", False) for a in articles),
            "articles": articles
        }

market_data_service = MarketDataService()
