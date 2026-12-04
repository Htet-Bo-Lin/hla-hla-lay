"""
Pydantic v2 Schemas for Hla Hla Lay (လှလှလေး) — Phase 2 Architecture
"""
import uuid
from datetime import date, time, datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict, HttpUrl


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


class PortfolioCategoryResponse(BaseModel):
    id: str
    name_my: str
    name_en: str
    description_my: str
    description_en: Optional[str] = None
    sort_order: int


class ServiceItemResponse(BaseModel):
    id: str
    category_id: str
    title_my: str
    title_en: Optional[str] = None
    price_mmk: int
    duration_minutes: int
    includes_hair: bool


class SocialLinkCreateRequest(BaseModel):
    platform: str = Field(
        ...,
        pattern="^(INSTAGRAM|FACEBOOK|TIKTOK|YOUTUBE|WEBSITE|OTHER)$"
    )
    url: str = Field(..., min_length=5, max_length=500)
    display_name: Optional[str] = None


class SocialLinkResponse(BaseModel):
    id: str
    artist_id: str
    platform: str
    url: str
    display_name: Optional[str] = None
    is_verified: bool = False  # Must default to False
    sort_order: int = 0


class PortfolioPhotoCreateRequest(BaseModel):
    category_id: str
    media_url: str
    thumbnail_url: Optional[str] = None
    caption_my: Optional[str] = None
    caption_en: Optional[str] = None
    service_tags: Optional[str] = None
    is_client_photo: bool = True
    client_id: Optional[str] = None
    booking_id: Optional[str] = None
    is_featured: bool = False


class PortfolioPhotoResponse(BaseModel):
    id: str
    artist_id: str
    category_id: str
    media_url: str
    thumbnail_url: Optional[str] = None
    caption_my: Optional[str] = None
    caption_en: Optional[str] = None
    service_tags: Optional[str] = None
    is_client_photo: bool
    client_id: Optional[str] = None
    booking_id: Optional[str] = None
    is_public: bool
    is_featured: bool
    sort_order: int
    consent_status: Optional[str] = None
    created_at: str


class PhotoConsentResponse(BaseModel):
    id: str
    photo_id: str
    photo_url: str
    artist_id: str
    artist_name: str
    client_id: str
    client_name: str
    booking_id: Optional[str] = None
    consent_status: str
    consent_version: str
    policy_reference: str
    requested_at: str
    responded_at: Optional[str] = None
    revoked_at: Optional[str] = None
    revocation_reason: Optional[str] = None


class PhotoConsentActionRequest(BaseModel):
    action: str = Field(..., pattern="^(APPROVE|REJECT|REVOKE)$")
    revocation_reason: Optional[str] = None


class ArtistProfileResponse(BaseModel):
    id: str
    business_name: str
    slug: str
    status: str = "APPROVED"
    bio_my: str
    bio_en: Optional[str] = None
    experience_years: int
    township_pcode: str
    township_name_my: str
    region_name_my: str
    studio_address: Optional[str] = None
    cover_photo_url: Optional[str] = None
    travels_to_client: bool
    is_verified: bool
    is_sample: bool = False
    sample_notice_my: Optional[str] = None
    rating_average: float
    total_reviews: int
    starting_price_mmk: int
    avatar_url: Optional[str] = None
    services: List[ServiceItemResponse] = []
    social_links: List[SocialLinkResponse] = []
    portfolio: List[PortfolioPhotoResponse] = []


class ArtistApplicationCreateRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    phone_number: str = Field(..., min_length=7, max_length=25)
    email: Optional[str] = None
    business_name: str = Field(..., min_length=2, max_length=150)
    township_pcode: str = Field(..., min_length=5, max_length=15)
    studio_address: Optional[str] = None
    experience_years: int = Field(..., ge=0, le=50)
    bio_my: str = Field(..., min_length=10)
    bio_en: Optional[str] = None
    profile_photo_url: str = Field(..., min_length=5)
    cover_photo_url: Optional[str] = None
    nrc_or_id_document_url: str = Field(..., min_length=5)
    portfolio_sample_urls: Optional[str] = None


class ArtistApplicationResponse(BaseModel):
    id: str
    artist_id: str
    user_id: str
    status: str
    full_name: str
    phone_number: str
    email: Optional[str] = None
    business_name: str
    township_pcode: str
    township_name_my: str
    experience_years: int
    bio_my: str
    nrc_or_id_document_url: str
    portfolio_sample_urls: Optional[str] = None
    admin_reviewer_id: Optional[str] = None
    admin_decision_notes: Optional[str] = None
    submitted_at: str
    reviewed_at: Optional[str] = None


class AdminApplicationDecisionRequest(BaseModel):
    action: str = Field(..., pattern="^(APPROVE|REJECT|REQUEST_MORE_INFO|SUSPEND)$")
    admin_notes: Optional[str] = None


class AuditLogResponse(BaseModel):
    id: str
    actor_user_id: str
    action: str
    target_type: str
    target_id: str
    details: Optional[str] = None
    created_at: str


class BookingCreateRequest(BaseModel):
    client_name: str = Field(..., min_length=2, max_length=100)
    client_phone: str = Field(..., min_length=7, max_length=20)
    artist_id: str
    service_id: str
    appointment_date: str
    start_time: str
    venue_type: str = Field(default="CLIENT_VENUE", pattern="^(STUDIO|CLIENT_VENUE)$")
    venue_address: str = Field(..., min_length=5)
    client_notes: Optional[str] = None


class BookingActionRequest(BaseModel):
    action: str = Field(..., pattern="^(ACCEPT|REJECT|CANCEL)$")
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
