"""
Official Myanmar Administrative Locations Endpoint
Strictly adheres to official MIMU standards.
"""
from typing import List, Optional
from fastapi import APIRouter, Query

from app.schemas.schemas import LocationResponse
from app.data.sample_data import OFFICIAL_MYANMAR_LOCATIONS

router = APIRouter()


@router.get("/locations", response_model=List[LocationResponse], tags=["Locations"])
def list_myanmar_locations(
    region_pcode: Optional[str] = None
) -> List[LocationResponse]:
    """
    Returns official, verifiable Myanmar administrative locations.
    """
    if region_pcode and isinstance(region_pcode, str):
        results = [loc for loc in OFFICIAL_MYANMAR_LOCATIONS if loc["region_pcode"] == region_pcode]
    else:
        results = OFFICIAL_MYANMAR_LOCATIONS
        
    return [LocationResponse(**loc) for loc in results]
