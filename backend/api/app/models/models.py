"""
SQLAlchemy 2.0 ORM Models for Hla Hla Lay (လှလှလေး) — Phase 2 Architecture
Single unified portfolio system, multi-role security, artist application review pipeline,
artist social profiles, and client photo privacy consent engine.
"""
import uuid
from datetime import date, time, datetime
from decimal import Decimal
from typing import Optional, List
from sqlalchemy import (
    String, Text, Boolean, Integer, Numeric, Date, Time, 
    DateTime, ForeignKey, CheckConstraint, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base, TimestampMixin, get_utc_now


class LocationMyanmar(Base):
    __tablename__ = "locations_myanmar"

    pcode: Mapped[str] = mapped_column(String(15), primary_key=True)
    name_my: Mapped[str] = mapped_column(String(100), nullable=False)
    name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    region_pcode: Mapped[str] = mapped_column(String(10), nullable=False)
    region_my: Mapped[str] = mapped_column(String(100), nullable=False)
    region_en: Mapped[str] = mapped_column(String(100), nullable=False)
    latitude: Mapped[Decimal] = mapped_column(Numeric(10, 7), nullable=False)
    longitude: Mapped[Decimal] = mapped_column(Numeric(10, 7), nullable=False)

    # Relationships
    artists: Mapped[List["ArtistProfile"]] = relationship(back_populates="location")


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    supabase_auth_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), unique=True, nullable=False
    )
    phone_number: Mapped[Optional[str]] = mapped_column(String(25), unique=True, nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), unique=True, nullable=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    avatar_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    preferred_locale: Mapped[str] = mapped_column(String(5), default="my", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    roles: Mapped[List["UserRole"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    artist_profile: Mapped[Optional["ArtistProfile"]] = relationship(back_populates="user", uselist=False)
    client_bookings: Mapped[List["BookingRequest"]] = relationship(back_populates="client")
    photo_consents: Mapped[List["PortfolioPhotoConsent"]] = relationship(back_populates="client")


class UserRole(Base):
    __tablename__ = "user_roles"
    __table_args__ = (
        UniqueConstraint("user_id", "role", name="uq_user_role"),
        CheckConstraint("role IN ('CLIENT', 'ARTIST', 'ADMIN')", name="chk_role_valid"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    granted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=get_utc_now, nullable=False)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="roles")


class ArtistProfile(Base, TimestampMixin):
    __tablename__ = "artist_profiles"
    __table_args__ = (
        CheckConstraint(
            "status IN ('DRAFT', 'PENDING_REVIEW', 'NEEDS_MORE_INFORMATION', 'APPROVED', 'REJECTED', 'SUSPENDED')",
            name="chk_artist_status"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    business_name: Mapped[str] = mapped_column(String(150), nullable=False)
    slug: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    status: Mapped[str] = mapped_column(String(25), default="PENDING_REVIEW", nullable=False)
    bio_my: Mapped[str] = mapped_column(Text, nullable=False)
    bio_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    experience_years: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    township_pcode: Mapped[str] = mapped_column(
        String(15), ForeignKey("locations_myanmar.pcode"), nullable=False
    )
    studio_address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    cover_photo_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    travels_to_client: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_sample: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    rating_average: Mapped[Decimal] = mapped_column(Numeric(3, 2), default=Decimal("0.00"), nullable=False)
    total_reviews: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="artist_profile")
    location: Mapped["LocationMyanmar"] = relationship(back_populates="artists")
    applications: Mapped[List["ArtistApplication"]] = relationship(back_populates="artist", cascade="all, delete-orphan")
    social_links: Mapped[List["ArtistSocialLink"]] = relationship(back_populates="artist", cascade="all, delete-orphan")
    services: Mapped[List["Service"]] = relationship(back_populates="artist", cascade="all, delete-orphan")
    portfolio_photos: Mapped[List["ArtistPortfolioPhoto"]] = relationship(back_populates="artist", cascade="all, delete-orphan")
    bookings: Mapped[List["BookingRequest"]] = relationship(back_populates="artist")
    reviews: Mapped[List["Review"]] = relationship(back_populates="artist")


class ArtistApplication(Base):
    __tablename__ = "artist_applications"
    __table_args__ = (
        CheckConstraint(
            "status IN ('DRAFT', 'PENDING_REVIEW', 'NEEDS_MORE_INFORMATION', 'APPROVED', 'REJECTED', 'SUSPENDED')",
            name="chk_application_status"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    artist_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("artist_profiles.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(25), default="PENDING_REVIEW", nullable=False)
    nrc_or_id_document_url: Mapped[str] = mapped_column(Text, nullable=False)
    submitted_experience_years: Mapped[int] = mapped_column(Integer, nullable=False)
    portfolio_sample_urls: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    admin_reviewer_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    admin_decision_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=get_utc_now, nullable=False)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    artist: Mapped["ArtistProfile"] = relationship(back_populates="applications")


class ArtistSocialLink(Base):
    __tablename__ = "artist_social_links"
    __table_args__ = (
        CheckConstraint(
            "platform IN ('INSTAGRAM', 'FACEBOOK', 'TIKTOK', 'YOUTUBE', 'WEBSITE', 'OTHER')",
            name="chk_social_platform"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    artist_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("artist_profiles.id", ondelete="CASCADE"), nullable=False
    )
    platform: Mapped[str] = mapped_column(String(20), nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    display_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False) # Must default to False
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    artist: Mapped["ArtistProfile"] = relationship(back_populates="social_links")


class ServiceCategory(Base):
    __tablename__ = "service_categories"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name_my: Mapped[str] = mapped_column(String(100), nullable=False)
    name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    description_my: Mapped[str] = mapped_column(Text, nullable=False)
    description_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    icon_name: Mapped[str] = mapped_column(String(50), default="sparkles", nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    services: Mapped[List["Service"]] = relationship(back_populates="category")


class PortfolioCategory(Base):
    __tablename__ = "portfolio_categories"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name_my: Mapped[str] = mapped_column(String(100), nullable=False)
    name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    description_my: Mapped[str] = mapped_column(Text, nullable=False)
    description_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    photos: Mapped[List["ArtistPortfolioPhoto"]] = relationship(back_populates="category")


class Service(Base, TimestampMixin):
    __tablename__ = "services"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    artist_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("artist_profiles.id", ondelete="CASCADE"), nullable=False
    )
    category_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("service_categories.id"), nullable=False
    )
    title_my: Mapped[str] = mapped_column(String(150), nullable=False)
    title_en: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    description_my: Mapped[str] = mapped_column(Text, nullable=False)
    description_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    price_mmk: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    includes_hair: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    artist: Mapped["ArtistProfile"] = relationship(back_populates="services")
    category: Mapped["ServiceCategory"] = relationship(back_populates="services")


class ArtistPortfolioPhoto(Base):
    """
    Single unified portfolio model managing photographs, privacy, and consent state.
    Replaces and unifies legacy portfolio_media.
    """
    __tablename__ = "artist_portfolio_photos"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    artist_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("artist_profiles.id", ondelete="CASCADE"), nullable=False
    )
    category_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("portfolio_categories.id"), nullable=False
    )
    media_url: Mapped[str] = mapped_column(Text, nullable=False)
    thumbnail_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    caption_my: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    caption_en: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    service_tags: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_client_photo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    client_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    booking_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("booking_requests.id"), nullable=True
    )
    is_public: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=get_utc_now, nullable=False)

    # Relationships
    artist: Mapped["ArtistProfile"] = relationship(back_populates="portfolio_photos")
    category: Mapped["PortfolioCategory"] = relationship(back_populates="photos")
    consent: Mapped[Optional["PortfolioPhotoConsent"]] = relationship(
        back_populates="photo", uselist=False, cascade="all, delete-orphan"
    )


class PortfolioPhotoConsent(Base):
    """
    Mandatory privacy record enforcing that no identifiable client photograph
    is published without explicit client consent.
    """
    __tablename__ = "portfolio_photo_consents"
    __table_args__ = (
        CheckConstraint(
            "consent_status IN ('PENDING', 'APPROVED', 'REJECTED', 'REVOKED')",
            name="chk_consent_status"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    photo_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("artist_portfolio_photos.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    artist_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("artist_profiles.id"), nullable=False
    )
    client_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    booking_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("booking_requests.id"), nullable=True
    )
    consent_status: Mapped[str] = mapped_column(String(25), default="PENDING", nullable=False)
    consent_version: Mapped[str] = mapped_column(String(20), default="v1.0-2026", nullable=False)
    policy_reference: Mapped[str] = mapped_column(
        Text, default="Myanmar Beauty & Client Image Privacy Policy 2026", nullable=False
    )
    secure_token: Mapped[Optional[str]] = mapped_column(String(64), unique=True, nullable=True)
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=get_utc_now, nullable=False)
    responded_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    revocation_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    photo: Mapped["ArtistPortfolioPhoto"] = relationship(back_populates="consent")
    client: Mapped["User"] = relationship(back_populates="photo_consents")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    actor_user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    target_type: Mapped[str] = mapped_column(String(50), nullable=False)
    target_id: Mapped[str] = mapped_column(String(100), nullable=False)
    details: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=get_utc_now, nullable=False)


class BookingRequest(Base, TimestampMixin):
    __tablename__ = "booking_requests"
    __table_args__ = (
        CheckConstraint(
            "status IN ('REQUESTED', 'ACCEPTED', 'REJECTED', 'CONFIRMED', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED')",
            name="chk_booking_status"
        ),
        CheckConstraint("venue_type IN ('STUDIO', 'CLIENT_VENUE')", name="chk_venue_type"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    client_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    artist_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("artist_profiles.id"), nullable=False
    )
    service_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("services.id"), nullable=False
    )
    appointment_date: Mapped[date] = mapped_column(Date, nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    status: Mapped[str] = mapped_column(String(25), default="REQUESTED", nullable=False)
    total_amount_mmk: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    venue_type: Mapped[str] = mapped_column(String(20), default="CLIENT_VENUE", nullable=False)
    venue_address: Mapped[str] = mapped_column(Text, nullable=False)
    client_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    artist_response: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    client: Mapped["User"] = relationship(back_populates="client_bookings")
    artist: Mapped["ArtistProfile"] = relationship(back_populates="bookings")
    service: Mapped["Service"] = relationship()
    payments: Mapped[List["ManualPaymentRecord"]] = relationship(back_populates="booking", cascade="all, delete-orphan")
    review: Mapped[Optional["Review"]] = relationship(back_populates="booking", uselist=False)


class ManualPaymentRecord(Base):
    __tablename__ = "manual_payment_records"
    __table_args__ = (
        CheckConstraint("payment_type IN ('DEPOSIT', 'FULL_PAYMENT')", name="chk_payment_type"),
        CheckConstraint(
            "payment_status IN ('PENDING', 'MANUALLY_RECORDED', 'CONFIRMED', 'WAIVED', 'REFUNDED')",
            name="chk_payment_status"
        ),
        CheckConstraint(
            "payment_method IN ('MANUAL_CASH_ON_DAY', 'MANUAL_KBZPAY_TRANSFER', 'MANUAL_WAVEPAY_TRANSFER', 'MANUAL_AYAPAY_TRANSFER', 'MANUAL_CBPAY_TRANSFER')",
            name="chk_payment_method"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    booking_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("booking_requests.id", ondelete="CASCADE"), nullable=False
    )
    amount_mmk: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    payment_type: Mapped[str] = mapped_column(String(20), default="DEPOSIT", nullable=False)
    payment_status: Mapped[str] = mapped_column(String(25), default="PENDING", nullable=False)
    payment_method: Mapped[str] = mapped_column(String(30), nullable=False)
    transaction_ref: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=get_utc_now, nullable=False)

    # Relationships
    booking: Mapped["BookingRequest"] = relationship(back_populates="payments")


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (
        CheckConstraint("rating >= 1 AND rating <= 5", name="chk_rating_range"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    booking_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("booking_requests.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    client_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    artist_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("artist_profiles.id"), nullable=False)
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    comment_my: Mapped[str] = mapped_column(Text, nullable=False)
    comment_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=get_utc_now, nullable=False)

    # Relationships
    booking: Mapped["BookingRequest"] = relationship(back_populates="review")
    artist: Mapped["ArtistProfile"] = relationship(back_populates="reviews")
