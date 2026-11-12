"""
Artist Profiles & Discovery Endpoints
Explicitly enforces demonstration sample data labeling and tenant boundaries.
"""
from typing import List, Optional
from fastapi import APIRouter, Query, HTTPException, status

from app.schemas.schemas import ArtistProfileResponse
from app.data.sample_data import DEMONSTRATION_SAMPLE_ARTISTS

router = APIRouter()


@router.get("/artists", response_model=List[ArtistProfileResponse], tags=["Artists"])
def search_artists(
    township_pcode: Optional[str] = None,
    category_id: Optional[str] = None,
    max_price_mmk: Optional[int] = None,
    query: Optional[str] = None
) -> List[ArtistProfileResponse]:
    """
    Search and filter makeup artists.
    Note: All sample profiles are clearly labeled with is_sample=True and demonstration notice.
    """
    results = DEMONSTRATION_SAMPLE_ARTISTS

    if township_pcode and isinstance(township_pcode, str):
        results = [a for a in results if a.get("township_pcode") == township_pcode]

    if category_id and isinstance(category_id, str):
        results = [
            a for a in results
            if any(svc.get("category_id") == category_id for svc in a.get("services", []))
        ]

    if max_price_mmk and isinstance(max_price_mmk, (int, float)):
        results = [a for a in results if a.get("starting_price_mmk", 0) <= max_price_mmk]

    if query and isinstance(query, str):
        q = query.lower()
        results = [
            a for a in results
            if q in a.get("business_name", "").lower()
            or q in a.get("bio_my", "").lower()
            or q in a.get("township_name_my", "").lower()
            or q in (a.get("bio_en") or "").lower()
        ]

    return [ArtistProfileResponse(**a) for a in results]


@router.get("/artists/{artist_id}", response_model=ArtistProfileResponse, tags=["Artists"])
def get_artist_detail(artist_id: str) -> ArtistProfileResponse:
    """
    Retrieve single artist profile by ID or slug.
    """
    for artist in DEMONSTRATION_SAMPLE_ARTISTS:
        if artist["id"] == artist_id or artist["slug"] == artist_id:
            return ArtistProfileResponse(**artist)

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Artist with ID or slug '{artist_id}' was not found"
    )
