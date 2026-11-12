"""
Makeup Services & Categories Endpoint
"""
from typing import List
from fastapi import APIRouter

from app.schemas.schemas import ServiceCategoryResponse
from app.data.sample_data import CANONICAL_SERVICE_CATEGORIES

router = APIRouter()


@router.get("/services/categories", response_model=List[ServiceCategoryResponse], tags=["Services"])
def list_service_categories() -> List[ServiceCategoryResponse]:
    """
    Returns canonical makeup service categories with Burmese and English names.
    """
    return [ServiceCategoryResponse(**cat) for cat in CANONICAL_SERVICE_CATEGORIES]
