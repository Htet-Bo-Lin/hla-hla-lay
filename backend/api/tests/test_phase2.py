"""
Comprehensive Automated Tests for Phase 2:
1. Canonical 10 Portfolio Categories
2. Open Artist Registration & Application Review Lifecycle (PENDING_REVIEW -> APPROVED / REJECTED)
3. Exclusion of Unapproved Artists from Public Discovery
4. Social Media Links CRUD, Validation & Default is_verified=False
5. Client Photo Privacy Consent Engine:
   - Private storage default for client photos (is_public=False)
   - Artist cannot approve consent on behalf of client (HTTP 403)
   - Client approval publishes photo (is_public=True)
   - Client revocation immediately removes photo from public view
6. Audit Logging for Administrative Actions
"""
import pytest
from fastapi import HTTPException

from app.api.v1.endpoints.categories import list_portfolio_categories
from app.api.v1.endpoints.artists import (
    search_artists,
    get_artist_detail,
    register_artist_application,
    add_artist_social_link,
    delete_artist_social_link,
    upload_portfolio_photo,
    DYNAMIC_ARTISTS,
    APPLICATIONS_STORE,
    CONSENTS_STORE,
    AUDIT_LOGS_STORE
)
from app.api.v1.endpoints.admin import (
    list_artist_applications,
    review_artist_application,
    list_audit_logs
)
from app.api.v1.endpoints.consents import (
    list_client_consents,
    act_on_photo_consent
)
from app.schemas.schemas import (
    ArtistApplicationCreateRequest,
    SocialLinkCreateRequest,
    PortfolioPhotoCreateRequest,
    AdminApplicationDecisionRequest,
    PhotoConsentActionRequest
)


def test_portfolio_categories_count_and_fields():
    """Verify exactly 10 standardized portfolio categories are returned."""
    categories = list_portfolio_categories()
    assert len(categories) == 10
    ids = [c.id for c in categories]
    assert "bridal" in ids
    assert "pre_wedding" in ids
    assert "engagement" in ids
    assert "party" in ids
    assert "natural" in ids
    assert "soft_glam" in ids
    assert "traditional" in ids
    assert "editorial" in ids
    assert "graduation" in ids
    assert "other" in ids

    for cat in categories:
        assert len(cat.name_my) > 0
        assert len(cat.name_en) > 0
        assert cat.sort_order > 0


def test_artist_registration_and_admin_review_lifecycle():
    """
    Test open self-registration, initial PENDING_REVIEW status,
    exclusion from public search, and admin approval with audit log.
    """
    artist_user = {
        "id": "u-test-applicant-999",
        "email": "testartist@hlahlalay.internal",
        "roles": ["ARTIST"]
    }
    admin_user = {
        "id": "u-admin-super",
        "email": "admin@hlahlalay.internal",
        "roles": ["ADMIN"]
    }

    # 1. Register new artist
    reg_req = ArtistApplicationCreateRequest(
        full_name="ခင်သဇင် (Khin Thazin)",
        phone_number="09450011223",
        email="thazin@example.com",
        business_name="Thazin Bridal Glam Studio",
        township_pcode="MMR013006",
        studio_address="အမှတ် ၁၂၊ ဆရာစံလမ်း၊ ဗဟန်း၊ ရန်ကုန်",
        experience_years=5,
        bio_my="ဗဟန်းမြို့နယ်တွင် စတူဒီယိုဖွင့်လှစ်ထားပြီး သဘာဝဆန်ဆန် သတို့သမီးမိတ်ကပ်ကို အဓိကထား ဝန်ဆောင်မှုပေးပါသည်။",
        bio_en="Specializing in glowing natural bridal aesthetics in Bahan.",
        profile_photo_url="https://images.unsplash.com/photo-1544005313-94ddf0286df2?auto=format&fit=crop&w=400&q=80",
        cover_photo_url="https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=1200&q=80",
        nrc_or_id_document_url="https://storage.hlahlalay.internal/private/nrc_thazin.jpg",
        portfolio_sample_urls="https://instagram.com/thazinglam"
    )

    app_resp = register_artist_application(payload=reg_req, current_user=artist_user)
    assert app_resp.status == "PENDING_REVIEW"
    assert app_resp.full_name == "ခင်သဇင် (Khin Thazin)"
    assert app_resp.township_pcode == "MMR013006"
    artist_id = app_resp.artist_id
    application_id = app_resp.id

    # 2. Hard Security Constraint: Artist MUST NOT appear in public search results while PENDING_REVIEW
    public_artists = search_artists(query="Thazin")
    assert not any(a.id == artist_id for a in public_artists)

    # 3. Admin views application queue
    pending_apps = list_artist_applications(status_filter="PENDING_REVIEW", current_user=admin_user)
    assert any(a.id == application_id for a in pending_apps)

    # 4. Admin requests more information
    info_req = AdminApplicationDecisionRequest(
        action="REQUEST_MORE_INFO",
        decision_notes="ကျေးဇူးပြု၍ NRC ကျောဘက်ဓာတ်ပုံ ထပ်မံတင်ပြပေးပါရန်။"
    )
    info_resp = review_artist_application(app_id=application_id, payload=info_req, current_user=admin_user)
    assert info_resp.status == "NEEDS_MORE_INFORMATION"

    # Still excluded from public search
    assert not any(a.id == artist_id for a in search_artists(query="Thazin"))

    # 5. Admin approves application
    approve_req = AdminApplicationDecisionRequest(
        action="APPROVE",
        decision_notes="Identity verified. Approved for public listing."
    )
    approved_resp = review_artist_application(app_id=application_id, payload=approve_req, current_user=admin_user)
    assert approved_resp.status == "APPROVED"

    # 6. Now artist MUST appear in public search results
    approved_search = search_artists(query="Thazin")
    assert any(a.id == artist_id for a in approved_search)

    # 7. Verify Audit Log recorded actions
    audit_logs = list_audit_logs(current_user=admin_user)
    artist_audits = [log for log in audit_logs if log.target_id == application_id]
    assert len(artist_audits) >= 2
    actions = [log.action for log in artist_audits]
    assert "APPLICATION_REQUEST_MORE_INFO" in actions
    assert "APPLICATION_APPROVE" in actions


def test_social_media_links_validation_and_is_verified_default_false():
    """Verify social media URL format validation and that is_verified defaults to False."""
    artist_id = "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d"  # May Thu Aung
    artist_user = {
        "id": "u-maythu-001",
        "roles": ["ARTIST"],
        "artist_profile_id": artist_id
    }

    # Valid Instagram link
    valid_link_req = SocialLinkCreateRequest(
        platform="INSTAGRAM",
        url="https://instagram.com/maythu_official",
        display_name="@maythu_official"
    )
    link_resp = add_artist_social_link(artist_id=artist_id, payload=valid_link_req, current_user=artist_user)
    assert link_resp.platform == "INSTAGRAM"
    assert link_resp.url == "https://instagram.com/maythu_official"
    # STRICT REQUIREMENT: Do not automatically mark social media links as verified!
    assert link_resp.is_verified is False

    # Invalid Instagram link (invalid domain/format)
    invalid_link_req = SocialLinkCreateRequest(
        platform="INSTAGRAM",
        url="https://invalid-site.com/not-instagram",
        display_name="@invalid"
    )
    with pytest.raises(HTTPException) as exc_info:
        add_artist_social_link(artist_id=artist_id, payload=invalid_link_req, current_user=artist_user)
    assert exc_info.value.status_code == 400

    # Delete social link
    delete_artist_social_link(artist_id=artist_id, link_id=link_resp.id, current_user=artist_user)


def test_client_photo_privacy_and_consent_lifecycle():
    """
    Test mandatory client privacy consent workflow:
    1. Upload client photo -> is_public=False, consent=PENDING.
    2. Private photo excluded from public artist profile.
    3. Artist cannot approve consent (HTTP 403).
    4. Client approves -> is_public=True, visible in public profile.
    5. Client revokes -> is_public=False immediately, removed from public view.
    """
    artist_id = "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d"
    artist_user = {
        "id": "u-maythu-001",
        "roles": ["ARTIST"],
        "artist_profile_id": artist_id
    }
    client_id = "u-real-client-123"
    client_user = {"id": client_id, "email": "client@example.com", "roles": ["CLIENT"]}

    # 1. Artist uploads client photo
    photo_req = PortfolioPhotoCreateRequest(
        category_id="bridal",
        media_url="https://storage.hlahlalay.internal/private/bride_priv_01.jpg",
        caption_my="မင်္ဂလာနံနက်ခင်း သတို့သမီး မိတ်ကပ်လက်ရာ",
        caption_en="Morning bridal glow on lovely bride",
        service_tags="Bridal, Radiant",
        is_client_photo=True,
        client_id=client_id,
        booking_id="b-sample-123",
        is_featured=False
    )

    photo_resp = upload_portfolio_photo(artist_id=artist_id, payload=photo_req, current_user=artist_user)
    photo_id = photo_resp.id

    # STRICT REQUIREMENT: Client photo must default to private (is_public=False)
    assert photo_resp.is_public is False
    assert photo_resp.consent_status == "PENDING"

    # 2. Verify excluded from public artist detail view
    public_detail = get_artist_detail(artist_id)
    assert not any(p.id == photo_id for p in public_detail.portfolio)

    # 3. Find consent request in client's inbox
    client_consents = list_client_consents(status_filter="PENDING", current_user=client_user)
    consent = next((c for c in client_consents if c.photo_id == photo_id), None)
    assert consent is not None
    consent_id = consent.id

    # 4. STRICT SECURITY REQUIREMENT: Artist CANNOT approve consent on behalf of client!
    with pytest.raises(HTTPException) as exc_info:
        act_on_photo_consent(
            consent_id=consent_id,
            payload=PhotoConsentActionRequest(action="APPROVE"),
            current_user=artist_user # Artist attempts to act as client
        )
    assert exc_info.value.status_code == 403

    # 5. Client approves photo consent
    approved_consent = act_on_photo_consent(
        consent_id=consent_id,
        payload=PhotoConsentActionRequest(action="APPROVE"),
        current_user=client_user
    )
    assert approved_consent.consent_status == "APPROVED"

    # Now photo MUST be public and visible in public artist detail view
    updated_detail = get_artist_detail(artist_id)
    public_photo = next((p for p in updated_detail.portfolio if p.id == photo_id), None)
    assert public_photo is not None
    assert public_photo.is_public is True

    # 6. Client revokes consent -> MUST immediately remove public access!
    revoked_consent = act_on_photo_consent(
        consent_id=consent_id,
        payload=PhotoConsentActionRequest(action="REVOKE", revocation_reason="Requested privacy removal"),
        current_user=client_user
    )
    assert revoked_consent.consent_status == "REVOKED"

    # Photo MUST IMMEDIATELY disappear from public profile
    post_revoke_detail = get_artist_detail(artist_id)
    assert not any(p.id == photo_id for p in post_revoke_detail.portfolio)
