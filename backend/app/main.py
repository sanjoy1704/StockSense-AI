"""
StockSense AI — FastAPI Backend Application
Phase 8: Background Processing, Export & Production Hardening
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.core.config import settings
from app.database.session import create_all_tables, engine
from app.api.health import router as health_router
from app.api.market import router as market_router
from app.api.stocks import router as stocks_router
from app.api.news import router as news_router
from app.api.auth import router as auth_router
from app.api.watchlist import router as watchlist_router
from app.api.chat import router as chat_router
from app.api.ai import router as ai_router
from app.api.rag import router as rag_router
from app.api.scheduler import router as scheduler_router
from app.api.system import router as system_router
from app.services.scheduler_service import scheduler_service

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="0.8.0",
    description="Advanced AI-Powered Indian Stock Market Intelligence and Analysis API",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup event: ensure all 11 tables exist & initialize background scheduler
@app.on_event("startup")
def on_startup():
    create_all_tables()
    try:
        scheduler_service.start(add_default_jobs=True)
    except Exception as e:
        import logging
        logging.getLogger("uvicorn").warning(f"Scheduler startup note: {e}")

# Shutdown event: cleanly stop background scheduler
@app.on_event("shutdown")
def on_shutdown():
    try:
        scheduler_service.shutdown()
    except Exception:
        pass

# API Routers
app.include_router(health_router, prefix=settings.API_V1_STR)
app.include_router(market_router, prefix=settings.API_V1_STR)
app.include_router(stocks_router, prefix=settings.API_V1_STR)
app.include_router(news_router, prefix=settings.API_V1_STR)
app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(watchlist_router, prefix=settings.API_V1_STR)
app.include_router(chat_router, prefix=settings.API_V1_STR)
app.include_router(ai_router, prefix=settings.API_V1_STR)
app.include_router(rag_router, prefix=settings.API_V1_STR)
app.include_router(scheduler_router, prefix=settings.API_V1_STR)
app.include_router(system_router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    return {
        "service": settings.PROJECT_NAME,
        "version": "0.8.0",
        "phase": "Phase 8: Background Processing, Export & Production Hardening",
        "database_connected": engine is not None,
        "documentation": "/docs",
        "endpoints": {
            "health": f"{settings.API_V1_STR}/health",
            "system_diagnostics": f"{settings.API_V1_STR}/system/status",
            "market_overview": f"{settings.API_V1_STR}/market/overview",
            "stocks": f"{settings.API_V1_STR}/stocks",
            "stock_search": f"{settings.API_V1_STR}/stocks/search?q={{symbol}}",
            "stock_detail": f"{settings.API_V1_STR}/stocks/{{symbol}}",
            "stock_history": f"{settings.API_V1_STR}/stocks/{{symbol}}/history",
            "news": f"{settings.API_V1_STR}/news",
            "register": f"{settings.API_V1_STR}/auth/register",
            "login": f"{settings.API_V1_STR}/auth/login",
            "profile": f"{settings.API_V1_STR}/auth/me",
            "watchlist": f"{settings.API_V1_STR}/watchlist",
            "chat_sessions": f"{settings.API_V1_STR}/chat/sessions",
            "chat_ask": f"{settings.API_V1_STR}/chat/ask",
            "chat_export": f"{settings.API_V1_STR}/chat/sessions/{{id}}/export?format=markdown",
            "scheduler_status": f"{settings.API_V1_STR}/scheduler/status"
        }
    }

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "error": "InternalServerError",
            "message": str(exc) if settings.ENVIRONMENT == "development" else "An unexpected error occurred.",
            "path": str(request.url.path)
        }
    )
