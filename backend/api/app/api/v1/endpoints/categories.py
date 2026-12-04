"""
Standardized Portfolio Categories Endpoints
"""
from typing import List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.schemas import PortfolioCategoryResponse
from app.data.sample_data import CANONICAL_PORTFOLIO_CATEGORIES
from app.db.session import get_db, require_db_in_production
from app.api.v1.endpoints.artists import _resolve_db

router = APIRouter()


@router.get("/portfolio/categories", response_model=List[PortfolioCategoryResponse], tags=["Portfolio"])
def list_portfolio_categories(
    db: Optional[Session] = Depends(get_db),
) -> List[PortfolioCategoryResponse]:
    """Returns the 10 canonical portfolio categories."""
    db = _resolve_db(db)
    require_db_in_production(db)

    if db:
        rows = db.execute(
            text(
                "SELECT id, name_my, name_en, description_my, description_en, sort_order "
                "FROM portfolio_categories ORDER BY sort_order"
            )
        ).fetchall()
        return [
            PortfolioCategoryResponse(
                id=r.id,
                name_my=r.name_my,
                name_en=r.name_en,
                description_my=r.description_my,
                description_en=r.description_en,
                sort_order=r.sort_order,
            )
            for r in rows
        ]

    return [PortfolioCategoryResponse(**cat) for cat in CANONICAL_PORTFOLIO_CATEGORIES]
