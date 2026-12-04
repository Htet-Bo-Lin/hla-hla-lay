"""
Automated Security, Authentication, and RBAC Guard Tests
Validates production fallback token rejection and client privacy guards.
"""
import pytest
from fastapi import HTTPException
from app.core.config import settings
from app.core.security import (
    create_access_token,
    decode_jwt_token,
    verify_client_consent_identity,
    require_artist_access
)


def test_jwt_generation_and_decoding():
    token = create_access_token({"sub": "u-artist-001", "roles": ["ARTIST"]})
    payload = decode_jwt_token(token)
    assert payload["sub"] == "u-artist-001"
    assert "ARTIST" in payload["roles"]


def test_production_strictly_disables_fallback():
    # Simulate production mode
    original_env = settings.ENVIRONMENT
    settings.ENVIRONMENT = "production"
    try:
        with pytest.raises(HTTPException) as exc_info:
            # An invalid token or mock token in production must be immediately rejected
            decode_jwt_token("test-token-u-client-001")
        assert exc_info.value.status_code == 401
    finally:
        settings.ENVIRONMENT = original_env


def test_client_consent_identity_guard():
    client_user = {"id": "client-123", "roles": ["CLIENT"]}
    artist_user = {"id": "artist-999", "roles": ["ARTIST"]}

    # Client verifying their own consent is allowed
    verify_client_consent_identity("client-123", client_user)

    # An artist attempting to approve consent on behalf of a client is strictly FORBIDDEN
    with pytest.raises(HTTPException) as exc_info:
        verify_client_consent_identity("client-123", artist_user)
    assert exc_info.value.status_code == 403
    assert "depicted client" in exc_info.value.detail


def test_artist_tenant_isolation_guard():
    artist_user = {
        "id": "u-artist-001",
        "roles": ["ARTIST"],
        "artist_profile_id": "artist-uuid-001"
    }

    # Accessing owned artist profile is allowed
    require_artist_access("artist-uuid-001", artist_user)

    # Accessing another artist's workspace is FORBIDDEN
    with pytest.raises(HTTPException) as exc_info:
        require_artist_access("artist-uuid-002", artist_user)
    assert exc_info.value.status_code == 403


def test_forged_jwt_role_claims_are_ignored(client):
    """
    PRIORITY 2: Never trust user-provided role claims in JWTs.
    Even if a JWT is signed with SUPABASE_JWT_SECRET and contains roles=['ADMIN'],
    get_current_user MUST resolve roles from the server-side user record.
    """
    forged_token = create_access_token({
        "sub": "00000000-0000-0000-0000-000000000001",  # u-client-001 (CLIENT)
        "roles": ["ADMIN"],  # Attacker attempts to escalate privilege via JWT claim
    })
    resp = client.get(
        "/api/v1/admin/applications",
        headers={"Authorization": f"Bearer {forged_token}"},
    )
    assert resp.status_code == 403


def test_unapproved_and_suspended_artists_excluded_from_public_search_and_profile(client):
    """
    PRIORITY 4 & 5:
    - Admin-only artist approval, rejection, and suspension.
    - Only APPROVED artists appear in public search AND public profile lookup.
    """
    client_token = create_access_token({"sub": "00000000-0000-0000-0000-000000000001"})
    admin_token = create_access_token({"sub": "00000000-0000-0000-0000-000000000003"})

    reg_payload = {
        "full_name": "မေမြတ်နိုး (May Myat Noe)",
        "phone_number": "09450099887",
        "email": "maymyatnoe@example.com",
        "business_name": "May Myat Noe Studio",
        "township_pcode": "MMR013006",
        "experience_years": 3,
        "bio_my": "ဗဟန်းမြို့နယ်တွင် မိတ်ကပ်ဝန်ဆောင်မှုပေးနေပါသည်။",
        "profile_photo_url": "https://example.com/profile.jpg",
        "nrc_or_id_document_url": "https://example.com/private/nrc.jpg",
    }
    reg_resp = client.post(
        "/api/v1/artists/register",
        json=reg_payload,
        headers={"Authorization": f"Bearer {client_token}"},
    )
    assert reg_resp.status_code == 201
    app_data = reg_resp.json()
    artist_id = app_data["artist_id"]
    app_id = app_data["id"]

    # While PENDING_REVIEW: excluded from public search AND public profile (404)
    search_resp = client.get("/api/v1/artists", params={"query": "May Myat Noe"})
    assert search_resp.status_code == 200
    assert not any(a["id"] == artist_id for a in search_resp.json())
    assert client.get(f"/api/v1/artists/{artist_id}").status_code == 404

    # Non-admin cannot approve
    non_admin_approve = client.post(
        f"/api/v1/admin/applications/{app_id}/action",
        json={"action": "APPROVE"},
        headers={"Authorization": f"Bearer {client_token}"},
    )
    assert non_admin_approve.status_code == 403

    # Admin approves -> visible in search and profile
    approve_resp = client.post(
        f"/api/v1/admin/applications/{app_id}/action",
        json={"action": "APPROVE", "admin_notes": "Verified"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert approve_resp.status_code == 200
    assert approve_resp.json()["status"] == "APPROVED"
    assert client.get(f"/api/v1/artists/{artist_id}").status_code == 200

    # Admin suspends -> immediately removed from public search and profile
    suspend_resp = client.post(
        f"/api/v1/admin/applications/{app_id}/action",
        json={"action": "SUSPEND", "admin_notes": "Policy review"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert suspend_resp.status_code == 200
    assert suspend_resp.json()["status"] == "SUSPENDED"
    assert client.get(f"/api/v1/artists/{artist_id}").status_code == 404


def test_artist_workspace_ownership_http_guard(client):
    """
    PRIORITY 7: Protect artist data with server-side ownership checks.
    """
    artist_token = create_access_token({"sub": "00000000-0000-0000-0000-000000000002"})  # u-artist-001
    other_artist_id = "b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e"  # Another artist

    resp = client.post(
        f"/api/v1/artists/{other_artist_id}/social-links",
        json={"platform": "INSTAGRAM", "url": "https://instagram.com/hijack"},
        headers={"Authorization": f"Bearer {artist_token}"},
    )
    assert resp.status_code == 403


def test_client_photo_consent_http_end_to_end_and_revocation(client):
    """
    PRIORITY 6:
    - Photos remain private until explicit client consent.
    - Artist cannot approve consent on behalf of client (403).
    - Client approval makes photo public; revocation removes public access immediately.
    """
    artist_id = "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d"
    artist_token = create_access_token({"sub": "00000000-0000-0000-0000-000000000002"})
    client_token = create_access_token({"sub": "00000000-0000-0000-0000-000000000001"})

    upload_resp = client.post(
        f"/api/v1/artists/{artist_id}/portfolio",
        json={
            "category_id": "bridal",
            "media_url": "https://storage.hlahlalay.internal/private/client_e2e.jpg",
            "caption_my": "သတို့သမီး မိတ်ကပ်",
            "is_client_photo": True,
            "client_id": "u-client-001",
        },
        headers={"Authorization": f"Bearer {artist_token}"},
    )
    assert upload_resp.status_code == 201
    photo = upload_resp.json()
    assert photo["is_public"] is False
    assert photo["consent_status"] == "PENDING"
    photo_id = photo["id"]

    # Private before consent
    detail_before = client.get(f"/api/v1/artists/{artist_id}").json()
    assert not any(p["id"] == photo_id for p in detail_before["portfolio"])

    # Client lists pending consents
    consents_resp = client.get(
        "/api/v1/client/consents",
        params={"status_filter": "PENDING"},
        headers={"Authorization": f"Bearer {client_token}"},
    )
    assert consents_resp.status_code == 200
    consent = next(c for c in consents_resp.json() if c["photo_id"] == photo_id)
    consent_id = consent["id"]

    # Artist cannot approve on behalf of client
    forged_approve = client.post(
        f"/api/v1/client/consents/{consent_id}/action",
        json={"action": "APPROVE"},
        headers={"Authorization": f"Bearer {artist_token}"},
    )
    assert forged_approve.status_code == 403

    # Client approves
    approve_resp = client.post(
        f"/api/v1/client/consents/{consent_id}/action",
        json={"action": "APPROVE"},
        headers={"Authorization": f"Bearer {client_token}"},
    )
    assert approve_resp.status_code == 200
    assert approve_resp.json()["consent_status"] == "APPROVED"

    detail_after = client.get(f"/api/v1/artists/{artist_id}").json()
    assert any(p["id"] == photo_id and p["is_public"] is True for p in detail_after["portfolio"])

    # Client revokes -> immediately removed from public profile
    revoke_resp = client.post(
        f"/api/v1/client/consents/{consent_id}/action",
        json={"action": "REVOKE", "revocation_reason": "Privacy preference"},
        headers={"Authorization": f"Bearer {client_token}"},
    )
    assert revoke_resp.status_code == 200
    assert revoke_resp.json()["consent_status"] == "REVOKED"

    detail_revoked = client.get(f"/api/v1/artists/{artist_id}").json()
    assert not any(p["id"] == photo_id for p in detail_revoked["portfolio"])


def test_production_config_validation_rejects_placeholder_secrets():
    """
    REQUIREMENT 2: Fail safely if production configuration uses dev placeholders.
    """
    original_env = settings.ENVIRONMENT
    settings.ENVIRONMENT = "production"
    try:
        with pytest.raises(RuntimeError) as exc_info:
            settings.validate_production_config()
        assert "SUPABASE_JWT_SECRET" in str(exc_info.value)
    finally:
        settings.ENVIRONMENT = original_env


def test_production_mode_disables_in_memory_fallback(client):
    """
    REQUIREMENT 2: In production, endpoints must fail safely (HTTP 503) rather
    than falling back to in-memory development stores when DB is unavailable.
    """
    from app.db.session import reset_db_cache

    original_env = settings.ENVIRONMENT
    original_url = settings.DATABASE_SYNC_URL
    settings.ENVIRONMENT = "production"
    settings.DATABASE_SYNC_URL = "postgresql://postgres:invalid@127.0.0.1:59999/nonexistent"
    reset_db_cache()
    try:
        resp_artists = client.get("/api/v1/artists")
        assert resp_artists.status_code == 503

        resp_locations = client.get("/api/v1/locations")
        assert resp_locations.status_code == 503

        resp_bookings = client.get("/api/v1/bookings")
        assert resp_bookings.status_code == 401
    finally:
        settings.ENVIRONMENT = original_env
        settings.DATABASE_SYNC_URL = original_url
        reset_db_cache()


def test_private_portfolio_storage_access_url_and_revocation(client):
    """
    REQUIREMENT 4 & 6:
    - Client photo upload URLs target the private bucket (`private-client-photos`).
    - Private photos cannot be accessed by anonymous/unrelated users (HTTP 403).
    - Owning artist and depicted client can access private photo URLs.
    - After client APPROVE, public access is permitted; after REVOKE, public access returns 403.
    """
    artist_id = "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d"
    artist_token = create_access_token({"sub": "00000000-0000-0000-0000-000000000002"})
    client_token = create_access_token({"sub": "00000000-0000-0000-0000-000000000001"})

    # 1. Request upload URL for a client photo -> private bucket
    up_url_resp = client.post(
        f"/api/v1/artists/{artist_id}/portfolio/upload-url",
        params={"filename": "bride_private.jpg", "is_client_photo": True},
        headers={"Authorization": f"Bearer {artist_token}"},
    )
    assert up_url_resp.status_code == 200
    up_data = up_url_resp.json()
    assert up_data["bucket"] == settings.SUPABASE_STORAGE_BUCKET_PRIVATE_CONSENT
    media_url = up_data["media_url"]

    # 2. Upload photo record
    photo_resp = client.post(
        f"/api/v1/artists/{artist_id}/portfolio",
        json={
            "category_id": "bridal",
            "media_url": media_url,
            "caption_my": "သီးသန့်ဓာတ်ပုံ",
            "is_client_photo": True,
            "client_id": "u-client-001",
        },
        headers={"Authorization": f"Bearer {artist_token}"},
    )
    assert photo_resp.status_code == 201
    photo_id = photo_resp.json()["id"]

    # 3. Anonymous caller blocked from private photo access-url (403)
    anon_access = client.get(f"/api/v1/artists/{artist_id}/portfolio/{photo_id}/access-url")
    assert anon_access.status_code == 403

    # 4. Owning artist & depicted client CAN access
    assert client.get(
        f"/api/v1/artists/{artist_id}/portfolio/{photo_id}/access-url",
        headers={"Authorization": f"Bearer {artist_token}"},
    ).status_code == 200
    assert client.get(
        f"/api/v1/artists/{artist_id}/portfolio/{photo_id}/access-url",
        headers={"Authorization": f"Bearer {client_token}"},
    ).status_code == 200

    # 5. Client approves -> anonymous caller allowed
    consents = client.get(
        "/api/v1/client/consents",
        params={"status_filter": "PENDING"},
        headers={"Authorization": f"Bearer {client_token}"},
    ).json()
    consent_id = next(c["id"] for c in consents if c["photo_id"] == photo_id)
    assert client.post(
        f"/api/v1/client/consents/{consent_id}/action",
        json={"action": "APPROVE"},
        headers={"Authorization": f"Bearer {client_token}"},
    ).status_code == 200

    assert client.get(f"/api/v1/artists/{artist_id}/portfolio/{photo_id}/access-url").status_code == 200

    # 6. Client revokes -> anonymous caller immediately blocked again (403)
    assert client.post(
        f"/api/v1/client/consents/{consent_id}/action",
        json={"action": "REVOKE"},
        headers={"Authorization": f"Bearer {client_token}"},
    ).status_code == 200
    assert client.get(f"/api/v1/artists/{artist_id}/portfolio/{photo_id}/access-url").status_code == 403


def test_booking_authorization_enforced_across_all_endpoints(client):
    """
    BLOCKER 1:
    - Unauthenticated requests to all booking endpoints return 401.
    - Clients create bookings for themselves; cannot ACCEPT/REJECT (403); can CANCEL own.
    - Artists can only view/manage bookings assigned to their own artist_profile_id.
    - Unrelated users cannot view, modify, or record payments on another user's booking (403).
    """
    artist_id = "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d"
    other_artist_id = "b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e"
    service_id = "s1111111-1111-1111-1111-111111111111"

    client_token = create_access_token({"sub": "00000000-0000-0000-0000-000000000001"})
    artist_token = create_access_token({"sub": "00000000-0000-0000-0000-000000000002"})
    other_user_token = create_access_token({"sub": "00000000-0000-0000-0000-000000000099"})

    # Temporarily register a second user in _MOCK_USERS_DB for cross-user isolation tests
    from app.core.security import _MOCK_USERS_DB
    _MOCK_USERS_DB["u-other-099"] = {
        "id": "u-other-099",
        "supabase_auth_id": "00000000-0000-0000-0000-000000000099",
        "full_name": "Other User",
        "phone_number": "09999999999",
        "email": "other@example.com",
        "roles": ["CLIENT"],
        "artist_profile_id": None,
        "is_active": True,
    }

    try:
        # 1. Unauthenticated requests -> 401
        assert client.get("/api/v1/bookings").status_code == 401
        assert client.post("/api/v1/bookings", json={}).status_code == 401
        assert client.get("/api/v1/bookings/b0000000-0000-0000-0000-000000000001").status_code == 401
        assert client.post("/api/v1/bookings/b0000000-0000-0000-0000-000000000001/action", json={"action": "ACCEPT"}).status_code == 401
        assert client.post("/api/v1/bookings/manual-payment", json={}).status_code == 401

        # 2. Client creates booking
        create_resp = client.post(
            "/api/v1/bookings",
            json={
                "client_name": "Su Myat Noe",
                "client_phone": "09420001122",
                "artist_id": artist_id,
                "service_id": service_id,
                "appointment_date": "2026-12-25",
                "start_time": "10:00",
                "venue_type": "CLIENT_VENUE",
                "venue_address": "Bahan, Yangon",
            },
            headers={"Authorization": f"Bearer {client_token}"},
        )
        assert create_resp.status_code == 201
        booking_id = create_resp.json()["id"]

        # 3. Unrelated user cannot view, act on, or pay for this booking (403)
        assert client.get(
            f"/api/v1/bookings/{booking_id}",
            headers={"Authorization": f"Bearer {other_user_token}"},
        ).status_code == 403
        assert client.post(
            f"/api/v1/bookings/{booking_id}/action",
            json={"action": "CANCEL"},
            headers={"Authorization": f"Bearer {other_user_token}"},
        ).status_code == 403
        assert client.post(
            "/api/v1/bookings/manual-payment",
            json={
                "booking_id": booking_id,
                "amount_mmk": 50000,
                "payment_type": "DEPOSIT",
                "payment_method": "MANUAL_KBZPAY_TRANSFER",
            },
            headers={"Authorization": f"Bearer {other_user_token}"},
        ).status_code == 403

        # 4. Client cannot ACCEPT/REJECT (artist-only) -> 403
        assert client.post(
            f"/api/v1/bookings/{booking_id}/action",
            json={"action": "ACCEPT"},
            headers={"Authorization": f"Bearer {client_token}"},
        ).status_code == 403

        # 5. Artist cannot query another artist's bookings -> 403
        assert client.get(
            "/api/v1/bookings",
            params={"artist_id": other_artist_id},
            headers={"Authorization": f"Bearer {artist_token}"},
        ).status_code == 403

        # 6. Assigned artist accepts -> ACCEPTED, then records manual payment -> CONFIRMED
        accept_resp = client.post(
            f"/api/v1/bookings/{booking_id}/action",
            json={"action": "ACCEPT", "artist_response": "Confirmed"},
            headers={"Authorization": f"Bearer {artist_token}"},
        )
        assert accept_resp.status_code == 200
        assert accept_resp.json()["status"] == "ACCEPTED"

        pay_resp = client.post(
            "/api/v1/bookings/manual-payment",
            json={
                "booking_id": booking_id,
                "amount_mmk": 100000,
                "payment_type": "DEPOSIT",
                "payment_method": "MANUAL_KBZPAY_TRANSFER",
            },
            headers={"Authorization": f"Bearer {artist_token}"},
        )
        assert pay_resp.status_code == 201
        assert client.get(
            f"/api/v1/bookings/{booking_id}",
            headers={"Authorization": f"Bearer {client_token}"},
        ).json()["status"] == "CONFIRMED"

        # 7. Client can cancel their own REQUESTED booking
        cancel_create = client.post(
            "/api/v1/bookings",
            json={
                "client_name": "Su Myat Noe",
                "client_phone": "09420001122",
                "artist_id": artist_id,
                "service_id": service_id,
                "appointment_date": "2026-12-26",
                "start_time": "11:00",
                "venue_type": "STUDIO",
                "venue_address": "Bahan Studio",
            },
            headers={"Authorization": f"Bearer {client_token}"},
        )
        cancel_id = cancel_create.json()["id"]
        cancel_resp = client.post(
            f"/api/v1/bookings/{cancel_id}/action",
            json={"action": "CANCEL"},
            headers={"Authorization": f"Bearer {client_token}"},
        )
        assert cancel_resp.status_code == 200
        assert cancel_resp.json()["status"] == "CANCELLED"
    finally:
        _MOCK_USERS_DB.pop("u-other-099", None)


def test_storage_production_guard_returns_503_when_unconfigured(client):
    """
    BLOCKER 2:
    If ENVIRONMENT=production and Supabase Storage is not configured,
    upload/access URL requests must return HTTP 503 (never storage_configured=False).
    """
    from app.services.storage import create_signed_upload_url, create_signed_read_url

    original_env = settings.ENVIRONMENT
    settings.ENVIRONMENT = "production"
    try:
        with pytest.raises(HTTPException) as up_exc:
            create_signed_upload_url("a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d", "test.jpg", True)
        assert up_exc.value.status_code == 503

        with pytest.raises(HTTPException) as read_exc:
            create_signed_read_url("supabase://private-client-photos/a1/test.jpg")
        assert read_exc.value.status_code == 503
    finally:
        settings.ENVIRONMENT = original_env
