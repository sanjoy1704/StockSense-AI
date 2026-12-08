from datetime import datetime, timezone
from fastapi import APIRouter
from app.schemas.stock import HealthResponse
from app.core.config import settings

router = APIRouter(tags=["Health"])

@router.get("/health", response_model=HealthResponse)
async def check_health() -> HealthResponse:
    """
    Health check endpoint returning system status and configuration mode.
    """
    return HealthResponse(
        status="healthy",
        service=settings.PROJECT_NAME,
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        timestamp=datetime.now(timezone.utc).isoformat(),
        demo_mode=settings.DEMO_MODE
    )
