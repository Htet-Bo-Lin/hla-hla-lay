"""
Database Session Management for Hla Hla Lay (လှလှလေး)

Provides synchronous SQLAlchemy sessions and a shared connection pool for
FastAPI endpoints and authentication lookups.

CONFIGURATION REQUIRED (backend/api/.env):
  DATABASE_SYNC_URL=postgresql://postgres:password@localhost:5432/hlahlalay_db

PRODUCTION RULE:
  In production (ENVIRONMENT=production), the in-memory fallback is STRICTLY
  DISABLED. Missing or unreachable database configuration fails safely with
  RuntimeError / HTTP 503.
"""
from typing import Generator, Optional

from fastapi import HTTPException, status
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, Session

from app.core.config import settings

_engine: Optional[Engine] = None
_session_factory: Optional[sessionmaker] = None
_db_checked: bool = False
_db_available: bool = False


def get_engine() -> Optional[Engine]:
    """
    Lazily initializes and caches the shared SQLAlchemy Engine.
    In production, raises RuntimeError if the database cannot be reached.
    In development, returns None if PostgreSQL is not running.
    """
    global _engine, _session_factory, _db_checked, _db_available

    if _db_checked:
        return _engine

    _db_checked = True
    try:
        engine = create_engine(
            settings.DATABASE_SYNC_URL,
            pool_pre_ping=True,
            pool_timeout=5,
            echo=False,
        )
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        _engine = engine
        _session_factory = sessionmaker(bind=engine, autocommit=False, autoflush=False)
        _db_available = True
        return _engine
    except Exception as exc:
        if settings.is_production:
            raise RuntimeError(
                f"FATAL: Cannot connect to production database. "
                f"Check DATABASE_SYNC_URL. Error: {exc}"
            ) from exc
        _engine = None
        _session_factory = None
        _db_available = False
        return None


def is_db_available() -> bool:
    """Returns True if PostgreSQL is reachable."""
    get_engine()
    return _db_available


def reset_db_cache() -> None:
    """Test helper to reset cached engine state."""
    global _engine, _session_factory, _db_checked, _db_available
    if _engine is not None:
        _engine.dispose()
    _engine = None
    _session_factory = None
    _db_checked = False
    _db_available = False


def require_db_in_production(db: Optional[Session]) -> None:
    """
    Hard guard ensuring development in-memory fallbacks can NEVER execute
    when ENVIRONMENT=production.
    """
    if db is None and settings.is_production:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Production database is not configured or unavailable.",
        )


def get_db() -> Generator[Optional[Session], None, None]:
    """
    FastAPI dependency yielding a database session.
    In production, fails safely if the database is unavailable.
    In development, yields None when PostgreSQL is not running.
    """
    try:
        get_engine()
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    if _session_factory is None:
        if settings.is_production:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Production database is unavailable.",
            )
        yield None
        return

    db: Session = _session_factory()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
