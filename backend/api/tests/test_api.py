"""
Automated Unit and Integration Tests for Hla Hla Lay (လှလှလေး) API
Directly validates all business logic, schemas, MIMU data, sample labeling, and booking lifecycle.
Runs reliably inside sandboxed and offline environments without socketpair dependencies.
"""
import pytest
from app.core.config import settings
from app.api.v1.endpoints.health import get_system_health
from app.api.v1.endpoints.locations import list_myanmar_locations
from app.api.v1.endpoints.services import list_service_categories
from app.api.v1.endpoints.artists import search_artists, get_artist_detail
from app.api.v1.endpoints.bookings import (
    create_booking_request,
    list_bookings,
    get_booking,
    respond_to_booking,
    record_manual_payment,
    IN_MEMORY_BOOKINGS
)
from app.schemas.schemas import (
    BookingCreateRequest,
    BookingActionRequest,
    ManualPaymentCreateRequest
)


def test_health_check_endpoint():
    """Verify system health, Asia/Yangon timezone, MMK currency, and Burmese locale."""
    health = get_system_health()
    assert health.status == "healthy"
    assert "လှလှလေး" in health.project_name
    assert health.timezone == "Asia/Yangon"
    assert health.currency == "MMK"
    assert health.primary_language == "my"
    assert health.demo_profiles_count >= 3
    assert "configured" in health.database_status


def test_official_myanmar_locations_mimu():
    """Verify official Myanmar administrative units against MIMU standards."""
    locations = list_myanmar_locations()
    assert len(locations) >= 8

    pcodes = [loc.pcode for loc in locations]
    assert "MMR013006" in pcodes  # Bahan, Yangon
    assert "MMR004001" in pcodes  # Chanayethazan, Mandalay
    assert "MMR018001" in pcodes  # Zabuthiri, Naypyidaw
    assert "MMR014001" in pcodes  # Taunggyi, Shan State

    for loc in locations:
        assert len(loc.name_my) > 0
        assert len(loc.name_en) > 0
        assert loc.latitude > 0
        assert loc.longitude > 0

    # Test filtering by region (Yangon Region MMR013)
    yangon_locs = list_myanmar_locations(region_pcode="MMR013")
    assert len(yangon_locs) >= 4
    for loc in yangon_locs:
        assert loc.region_pcode == "MMR013"


def test_service_categories():
    """Verify standard makeup categories and bilingual titles."""
    categories = list_service_categories()
    category_ids = [c.id for c in categories]
    assert "bridal" in category_ids
    assert "traditional_wedding" in category_ids
    assert "event_party" in category_ids
    assert "photoshoot" in category_ids

    bridal = next(c for c in categories if c.id == "bridal")
    assert "သတို့သမီး" in bridal.name_my
    assert bridal.name_en == "Bridal Makeup"


def test_sample_artist_profiles_strict_labeling():
    """Verify that all sample profiles are strictly labeled as demonstration data."""
    artists = search_artists()
    assert len(artists) >= 3

    for artist in artists:
        assert artist.is_sample is True
        assert "နမူနာ" in artist.sample_notice_my or "Sample" in artist.sample_notice_my
        assert artist.starting_price_mmk > 0
        assert len(artist.services) > 0

    # Test search by township
    bahan_artists = search_artists(township_pcode="MMR013006")
    assert len(bahan_artists) >= 1
    assert bahan_artists[0].township_pcode == "MMR013006"

    # Test search by category
    bridal_artists = search_artists(category_id="bridal")
    assert len(bridal_artists) >= 2


def test_artist_detail_lookup():
    """Verify single artist detail lookup by slug and ID."""
    artist = get_artist_detail("may-thu-aung-bridal")
    assert artist.slug == "may-thu-aung-bridal"
    assert artist.township_name_my == "ဗဟန်း"
    assert artist.is_sample is True


def test_booking_lifecycle_request_accept_and_manual_payment():
    """
    Test the full appointment booking flow:
    1. Client requests appointment (REQUESTED)
    2. Artist accepts (ACCEPTED)
    3. Manual payment is recorded (CONFIRMED)
    """
    # 1. Create booking request (authenticated client)
    client_user = {"id": "u-client-001", "roles": ["CLIENT"]}
    artist_user = {
        "id": "u-artist-001",
        "roles": ["ARTIST"],
        "artist_profile_id": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
    }

    req = BookingCreateRequest(
        client_name="မမြတ်နိုး (Myat Noe)",
        client_phone="+959450112233",
        artist_id="a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
        service_id="s1111111-1111-1111-1111-111111111111",
        appointment_date="2026-12-20",
        start_time="09:00",
        venue_type="CLIENT_VENUE",
        venue_address="ကမ္ဘောဇလမ်း၊ ဗဟန်းမြို့နယ်၊ ရန်ကုန်",
        client_notes="မင်္ဂလာမော်ကွန်းတင် လက်မှတ်ရေးထိုးပွဲအတွက် ပြင်ဆင်လိုပါသည်။"
    )
    booking = create_booking_request(req, current_user=client_user)
    assert booking.status == "REQUESTED"
    assert booking.total_amount_mmk == 450000
    booking_id = booking.id

    # 2. Assigned artist accepts the booking
    action = BookingActionRequest(
        action="ACCEPT",
        artist_response="ရက်ချိန်းအတည်ပြုပါသည်၊ အချိန်မီ ရောက်ရှိပါမည်။"
    )
    accepted = respond_to_booking(booking_id, action, current_user=artist_user)
    assert accepted.status == "ACCEPTED"
    assert "အတည်ပြုပါသည်" in accepted.artist_response

    # 3. Record manual advance deposit (Phase 1/2 manual payment architecture)
    payment_req = ManualPaymentCreateRequest(
        booking_id=booking_id,
        amount_mmk=150000,
        payment_type="DEPOSIT",
        payment_method="MANUAL_KBZPAY_TRANSFER",
        transaction_ref="KBZ-20261220-445566",
        notes="Advance deposit 150,000 MMK received via KBZPay QR"
    )
    payment = record_manual_payment(payment_req, current_user=artist_user)
    assert payment.payment_status == "MANUALLY_RECORDED"
    assert payment.amount_mmk == 150000

    # 4. Verify booking transitioned to CONFIRMED
    updated_booking = get_booking(booking_id, current_user=client_user)
    assert updated_booking.status == "CONFIRMED"
