"""
Official Myanmar Administrative Locations Endpoint
Strictly adheres to official MIMU standards.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.schemas import LocationResponse
from app.data.sample_data import OFFICIAL_MYANMAR_LOCATIONS
from app.db.session import get_db, require_db_in_production
from app.api.v1.endpoints.artists import _resolve_db

router = APIRouter()


@router.get("/locations", response_model=List[LocationResponse], tags=["Locations"])
def list_myanmar_locations(
    region_pcode: Optional[str] = None,
    db: Optional[Session] = Depends(get_db),
) -> List[LocationResponse]:
    """
    Returns official, verifiable Myanmar administrative locations.
    """
    db = _resolve_db(db)
    require_db_in_production(db)

    if db:
        sql_str = (
            "SELECT pcode, name_my, name_en, region_pcode, region_my, region_en, latitude, longitude "
            "FROM locations_myanmar"
        )
        params = {}
        if region_pcode and isinstance(region_pcode, str):
            sql_str += " WHERE region_pcode = :rp"
            params["rp"] = region_pcode
        rows = db.execute(text(sql_str), params).fetchall()
        return [
            LocationResponse(
                pcode=r.pcode,
                name_my=r.name_my,
                name_en=r.name_en,
                region_pcode=r.region_pcode,
                region_my=r.region_my,
                region_en=r.region_en,
                latitude=float(r.latitude),
                longitude=float(r.longitude),
            )
            for r in rows
        ]

    if region_pcode and isinstance(region_pcode, str):
        results = [loc for loc in OFFICIAL_MYANMAR_LOCATIONS if loc["region_pcode"] == region_pcode]
    else:
        results = OFFICIAL_MYANMAR_LOCATIONS

    return [LocationResponse(**loc) for loc in results]
