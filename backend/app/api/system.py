"""
StockSense AI — System Diagnostics & Health Status API
Provides consolidated operational metrics across Database, Market Data Provider,
FinBERT NLP Engine, FAISS Vector Store, and Background Scheduler.
"""

from datetime import datetime, timezone
from typing import Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.core.config import settings
from app.database.session import get_db, engine
from app.providers.yfinance_provider import yfinance_provider
from app.ai_engine.vector_store import vector_store
from app.ai_engine.event_classifier import FINANCIAL_EVENT_RULES
from app.services.scheduler_service import scheduler_service

router = APIRouter(prefix="/system", tags=["System Diagnostics"])


@router.get("/status")
async def get_system_diagnostics(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Consolidated operational health check and system status report.
    """
    now_utc = datetime.now(timezone.utc)

    # 1. Database Health
    db_status = "healthy"
    db_dialect = engine.dialect.name if engine else "unknown"
    table_count = 0
    try:
        if db_dialect == "sqlite":
            res = db.execute(text("SELECT count(*) FROM sqlite_master WHERE type='table';")).scalar()
            table_count = res or 0
        else:
            res = db.execute(text("SELECT count(*) FROM information_schema.tables WHERE table_schema = DATABASE();")).scalar()
            table_count = res or 0
    except Exception as e:
        db_status = f"degraded: {e}"

    # 2. Vector Store Health
    vs_stats = vector_store.get_stats()

    # 3. Market Data Provider Health
    provider_health = {
        "provider": "yfinance",
        "circuit_breaker_online": yfinance_provider._network_online,
        "cached_tickers_count": len(yfinance_provider._cache_quotes),
        "circuit_cooldown_sec": yfinance_provider.OFFLINE_COOLDOWN,
        "default_universe_count": len(yfinance_provider.get_tracked_universe())
    }

    # 4. Scheduler Health
    sched_status = scheduler_service.get_status()

    # 5. AI Engine Health
    ai_health = {
        "sentiment_engine": "FinBERT (Dual Engine: HuggingFace / Loughran-McDonald)",
        "supported_event_categories": len(FINANCIAL_EVENT_RULES),
        "embedding_dimension": vs_stats.get("dimension", 384),
        "vector_count": vs_stats.get("total_vectors", 0)
    }

    return {
        "status": "operational",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "timestamp_utc": now_utc.isoformat(),
        "database": {
            "status": db_status,
            "engine": db_dialect,
            "tables_detected": table_count
        },
        "market_provider": provider_health,
        "ai_engine": ai_health,
        "vector_store": vs_stats,
        "scheduler": {
            "is_running": sched_status.get("is_running"),
            "backend": sched_status.get("backend"),
            "jobs_count": len(sched_status.get("scheduled_jobs", [])),
            "registered_tasks": sched_status.get("registered_tasks")
        }
    }
