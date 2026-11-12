"""
Pydantic v2 Schemas for Hla Hla Lay (လှလှလေး) API
"""
import uuid
from datetime import date, time, datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class HealthResponse(BaseModel):
    status: str
    project_name: str
    version: str
    environment: str
    timezone: str
    currency: str
    primary_language: str
    database_status: str
    demo_profiles_count: int
    system_time_utc: str
    system_time_yangon: str


class LocationResponse(BaseModel):
    pcode: str
    name_my: str
    name_en: str
    region_pcode: str
    region_my: str
    region_en: str
    latitude: float
    longitude: float

    model_config = ConfigDict(from_attributes=True)


class ServiceCategoryResponse(BaseModel):
    id: str
    name_my: str
    name_en: str
    description_my: str
    description_en: Optional[str] = None
    icon_name: str
    sort_order: int


class ServiceItemResponse(BaseModel):
    id: str
    category_id: str
    title_my: str
    title_en: Optional[str] = None
    price_mmk: int
    duration_minutes: int
    includes_hair: bool


class PortfolioItemResponse(BaseModel):
    media_url: str
    caption_my: Optional[str] = None
    is_featured: bool


class ArtistProfileResponse(BaseModel):
    id: str
    business_name: str
    slug: str
    bio_my: str
    bio_en: Optional[str] = None
    experience_years: int
    township_pcode: str
    township_name_my: str
    region_name_my: str
    studio_address: Optional[str] = None
    travels_to_client: bool
    is_verified: bool
    is_sample: bool = True
    sample_notice_my: str
    rating_average: float
    total_reviews: int
    starting_price_mmk: int
    avatar_url: Optional[str] = None
    services: List[ServiceItemResponse] = []
    portfolio: List[PortfolioItemResponse] = []


class BookingCreateRequest(BaseModel):
    client_name: str = Field(..., min_length=2, max_length=100)
    client_phone: str = Field(..., min_length=7, max_length=20)
    artist_id: str
    service_id: str
    appointment_date: str  # YYYY-MM-DD
    start_time: str        # HH:MM
    venue_type: str = Field(default="CLIENT_VENUE", pattern="^(STUDIO|CLIENT_VENUE)$")
    venue_address: str = Field(..., min_length=5)
    client_notes: Optional[str] = None


class BookingActionRequest(BaseModel):
    action: str = Field(..., pattern="^(ACCEPT|REJECT)$")
    artist_response: Optional[str] = None


class BookingResponse(BaseModel):
    id: str
    client_name: str
    client_phone: str
    artist_id: str
    artist_name: str
    service_id: str
    service_title: str
    appointment_date: str
    start_time: str
    status: str
    total_amount_mmk: int
    venue_type: str
    venue_address: str
    client_notes: Optional[str] = None
    artist_response: Optional[str] = None
    created_at: str


class ManualPaymentCreateRequest(BaseModel):
    booking_id: str
    amount_mmk: int
    payment_type: str = Field(default="DEPOSIT", pattern="^(DEPOSIT|FULL_PAYMENT)$")
    payment_method: str = Field(
        ...,
        pattern="^(MANUAL_CASH_ON_DAY|MANUAL_KBZPAY_TRANSFER|MANUAL_WAVEPAY_TRANSFER|MANUAL_AYAPAY_TRANSFER|MANUAL_CBPAY_TRANSFER)$"
    )
    transaction_ref: Optional[str] = None
    notes: Optional[str] = None


class ManualPaymentResponse(BaseModel):
    id: str
    booking_id: str
    amount_mmk: int
    payment_type: str
    payment_status: str
    payment_method: str
    transaction_ref: Optional[str] = None
    notes: Optional[str] = None
    recorded_at: str
