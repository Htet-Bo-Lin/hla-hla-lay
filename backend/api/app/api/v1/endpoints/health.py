"""
Health Check & System Status Endpoint
"""
from datetime import datetime, timezone
from typing import Optional
import zoneinfo
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.core.config import settings
from app.schemas.schemas import HealthResponse
from app.data.sample_data import DEMONSTRATION_SAMPLE_ARTISTS
from app.db.session import get_db
from app.api.v1.endpoints.artists import _resolve_db

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["Health"])
def get_system_health(db: Optional[Session] = Depends(get_db)) -> HealthResponse:
    db = _resolve_db(db)
    now_utc = datetime.now(timezone.utc)

    try:
        yangon_tz = zoneinfo.ZoneInfo(settings.TIMEZONE)
        now_yangon = now_utc.astimezone(yangon_tz)
        yangon_str = now_yangon.strftime("%Y-%m-%d %H:%M:%S %Z")
    except Exception:
        yangon_str = now_utc.strftime("%Y-%m-%d %H:%M:%S (UTC+06:30 fallback)")

    db_status = "configured (PostgreSQL + PostGIS with SQLAlchemy 2.0 — dev fallback active)"
    if db is not None:
        try:
            db.execute(text("SELECT 1"))
            db_status = "connected (PostgreSQL + PostGIS with SQLAlchemy 2.0)"
        except Exception:
            db_status = "error (PostgreSQL connection failed)"
    elif settings.is_production:
        db_status = "unavailable (production database required)"

    return HealthResponse(
        status="healthy",
        project_name=settings.PROJECT_NAME,
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        timezone=settings.TIMEZONE,
        currency=settings.DEFAULT_CURRENCY,
        primary_language=settings.DEFAULT_LOCALE,
        database_status=db_status,
        demo_profiles_count=len(DEMONSTRATION_SAMPLE_ARTISTS),
        system_time_utc=now_utc.isoformat(),
        system_time_yangon=yangon_str,
    )
