"""
Makeup Services & Categories Endpoint
"""
from typing import List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.schemas import ServiceCategoryResponse
from app.data.sample_data import CANONICAL_SERVICE_CATEGORIES
from app.db.session import get_db, require_db_in_production
from app.api.v1.endpoints.artists import _resolve_db

router = APIRouter()


@router.get("/services/categories", response_model=List[ServiceCategoryResponse], tags=["Services"])
def list_service_categories(
    db: Optional[Session] = Depends(get_db),
) -> List[ServiceCategoryResponse]:
    """
    Returns canonical makeup service categories with Burmese and English names.
    """
    db = _resolve_db(db)
    require_db_in_production(db)

    if db:
        rows = db.execute(
            text(
                "SELECT id, name_my, name_en, description_my, description_en, icon_name, sort_order "
                "FROM service_categories ORDER BY sort_order"
            )
        ).fetchall()
        return [
            ServiceCategoryResponse(
                id=r.id,
                name_my=r.name_my,
                name_en=r.name_en,
                description_my=r.description_my,
                description_en=r.description_en,
                icon_name=r.icon_name,
                sort_order=r.sort_order,
            )
            for r in rows
        ]

    return [ServiceCategoryResponse(**cat) for cat in CANONICAL_SERVICE_CATEGORIES]
