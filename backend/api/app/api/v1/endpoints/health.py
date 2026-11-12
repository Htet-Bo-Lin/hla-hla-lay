"""
Health Check & System Status Endpoint
"""
from datetime import datetime, timezone
import zoneinfo
from fastapi import APIRouter

from app.core.config import settings
from app.schemas.schemas import HealthResponse
from app.data.sample_data import DEMONSTRATION_SAMPLE_ARTISTS

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["Health"])
def get_system_health() -> HealthResponse:
    now_utc = datetime.now(timezone.utc)
    
    try:
        yangon_tz = zoneinfo.ZoneInfo(settings.TIMEZONE)
        now_yangon = now_utc.astimezone(yangon_tz)
        yangon_str = now_yangon.strftime("%Y-%m-%d %H:%M:%S %Z")
    except Exception:
        yangon_str = now_utc.strftime("%Y-%m-%d %H:%M:%S (UTC+06:30 fallback)")

    return HealthResponse(
        status="healthy",
        project_name=settings.PROJECT_NAME,
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        timezone=settings.TIMEZONE,
        currency=settings.DEFAULT_CURRENCY,
        primary_language=settings.DEFAULT_LOCALE,
        database_status="configured (PostgreSQL + PostGIS with SQLAlchemy 2.0)",
        demo_profiles_count=len(DEMONSTRATION_SAMPLE_ARTISTS),
        system_time_utc=now_utc.isoformat(),
        system_time_yangon=yangon_str
    )
