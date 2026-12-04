"""
Mandatory Client Photo Privacy & Consent Endpoints

SECURITY CONTRACT:
  1. Only the depicted client (identified by their authenticated server-side user ID)
     may approve, reject, or revoke photo consent.
  2. Artists CANNOT approve consent on behalf of clients.
  3. Consent revocation IMMEDIATELY sets is_public=FALSE on the linked photo
     (removes from all public listings, including cached URLs).
  4. The client identity is verified against the server-side resolved user record,
     never against a caller-supplied field.

DATABASE STRATEGY: Operations persist to `portfolio_photo_consents` and
`artist_portfolio_photos` tables when the database is available.
In-memory fallback for development without a running database.
"""
import uuid
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, HTTPException, status, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.schemas import PhotoConsentResponse, PhotoConsentActionRequest
from app.core.security import get_current_user, verify_client_consent_identity
from app.db.session import get_db, require_db_in_production
from app.services.storage import revoke_public_portfolio_copy
from app.api.v1.endpoints.artists import (
    CONSENTS_STORE,
    DYNAMIC_ARTISTS,
    AUDIT_LOGS_STORE,
    _resolve_db,
)

router = APIRouter()


def _row_to_consent_response(row) -> PhotoConsentResponse:
    """Map a database row to a PhotoConsentResponse."""
    return PhotoConsentResponse(
        id=str(row.id),
        photo_id=str(row.photo_id),
        photo_url=row.photo_url,
        artist_id=str(row.artist_id),
        artist_name=row.artist_name,
        client_id=str(row.client_id),
        client_name=row.client_name,
        booking_id=str(row.booking_id) if row.booking_id else None,
        consent_status=row.consent_status,
        consent_version=row.consent_version,
        policy_reference=row.policy_reference,
        requested_at=row.requested_at.isoformat() if hasattr(row.requested_at, "isoformat") else str(row.requested_at),
        responded_at=row.responded_at.isoformat() if row.responded_at and hasattr(row.responded_at, "isoformat") else None,
        revoked_at=row.revoked_at.isoformat() if row.revoked_at and hasattr(row.revoked_at, "isoformat") else None,
        revocation_reason=row.revocation_reason,
    )


_CONSENT_SELECT = (
    "SELECT ppc.id, ppc.photo_id, app2.media_url AS photo_url, "
    "ppc.artist_id, ap.business_name AS artist_name, "
    "ppc.client_id, u.full_name AS client_name, "
    "ppc.booking_id, ppc.consent_status, ppc.consent_version, ppc.policy_reference, "
    "ppc.requested_at, ppc.responded_at, ppc.revoked_at, ppc.revocation_reason "
    "FROM portfolio_photo_consents ppc "
    "JOIN artist_portfolio_photos app2 ON app2.id = ppc.photo_id "
    "JOIN artist_profiles ap ON ap.id = ppc.artist_id "
    "JOIN users u ON u.id = ppc.client_id"
)


@router.get("/client/consents", response_model=List[PhotoConsentResponse], tags=["Client Privacy"])
def list_client_consents(
    status_filter: Optional[str] = Query(None),
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Optional[Session] = Depends(get_db),
) -> List[PhotoConsentResponse]:
    """
    List photo consent requests sent to the current authenticated client.
    Clients only see their own consent records (enforced server-side).
    """
    db = _resolve_db(db)
    require_db_in_production(db)
    client_id = current_user["id"]

    if db:
        try:
            sql_parts = [_CONSENT_SELECT, "WHERE ppc.client_id = :client_id"]
            params: Dict[str, Any] = {"client_id": client_id}
            if status_filter and isinstance(status_filter, str):
                sql_parts.append("AND ppc.consent_status = :status")
                params["status"] = status_filter
            sql_parts.append("ORDER BY ppc.requested_at DESC")

            rows = db.execute(text(" ".join(sql_parts)), params).fetchall()
            return [_row_to_consent_response(r) for r in rows]
        except Exception:
            db.rollback()
            raise

    # ── In-memory fallback ─────────────────────────────────────────────────
    consents = [c for c in CONSENTS_STORE.values() if c.get("client_id") == client_id]
    if status_filter and isinstance(status_filter, str):
        consents = [c for c in consents if c.get("consent_status") == status_filter]
    consents.sort(key=lambda x: x.get("requested_at", ""), reverse=True)
    return [PhotoConsentResponse(**c) for c in consents]


@router.post(
    "/client/consents/{consent_id}/action",
    response_model=PhotoConsentResponse,
    tags=["Client Privacy"],
)
def act_on_photo_consent(
    consent_id: str,
    payload: PhotoConsentActionRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Optional[Session] = Depends(get_db),
) -> PhotoConsentResponse:
    """
    Client action on a photo consent request.

    APPROVE: Client consents to publication. Photo becomes is_public=TRUE.
    REJECT:  Client declines. Photo remains private (is_public=FALSE).
    REVOKE:  Client withdraws consent. is_public immediately set to FALSE.
             Public access is removed instantly across all public listings.

    STRICT SECURITY GUARD:
      - Only the depicted client may call this endpoint.
      - Artists attempting to impersonate a client receive HTTP 403.
      - Identity is verified against the server-side resolved user ID.
      - If a booking_id is linked, booking ownership is verified server-side.
    """
    db = _resolve_db(db)
    require_db_in_production(db)
    if db:
        try:
            # Fetch consent record with photo and artist info
            row = db.execute(
                text(_CONSENT_SELECT + " WHERE ppc.id = :id"),
                {"id": consent_id},
            ).fetchone()
            if not row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Photo consent record not found.",
                )

            # IDENTITY GUARD: Only the depicted client may act
            verify_client_consent_identity(str(row.client_id), current_user)

            # BOOKING OWNERSHIP GUARD: Verify linked booking belongs to this client & artist
            if row.booking_id is not None:
                booking_row = db.execute(
                    text("SELECT client_id, artist_id FROM booking_requests WHERE id = :bid"),
                    {"bid": str(row.booking_id)},
                ).fetchone()
                if not booking_row or str(booking_row.client_id) != current_user["id"] or str(booking_row.artist_id) != str(row.artist_id):
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Booking ownership verification failed for this photo consent.",
                    )

            now = datetime.now(timezone.utc)
            photo_id = str(row.photo_id)
            artist_id = str(row.artist_id)

            if payload.action == "APPROVE":
                db.execute(
                    text(
                        "UPDATE portfolio_photo_consents "
                        "SET consent_status = 'APPROVED', responded_at = :now "
                        "WHERE id = :id"
                    ),
                    {"now": now, "id": consent_id},
                )
                # Make photo publicly visible
                db.execute(
                    text(
                        "UPDATE artist_portfolio_photos SET is_public = TRUE WHERE id = :id"
                    ),
                    {"id": photo_id},
                )

            elif payload.action == "REJECT":
                db.execute(
                    text(
                        "UPDATE portfolio_photo_consents "
                        "SET consent_status = 'REJECTED', responded_at = :now "
                        "WHERE id = :id"
                    ),
                    {"now": now, "id": consent_id},
                )
                db.execute(
                    text(
                        "UPDATE artist_portfolio_photos SET is_public = FALSE WHERE id = :id"
                    ),
                    {"id": photo_id},
                )

            elif payload.action == "REVOKE":
                db.execute(
                    text(
                        "UPDATE portfolio_photo_consents "
                        "SET consent_status = 'REVOKED', revoked_at = :now, "
                        "revocation_reason = :reason "
                        "WHERE id = :id"
                    ),
                    {"now": now, "reason": payload.revocation_reason, "id": consent_id},
                )
                # IMMEDIATE REVOCATION: remove from public access
                db.execute(
                    text(
                        "UPDATE artist_portfolio_photos SET is_public = FALSE WHERE id = :id"
                    ),
                    {"id": photo_id},
                )
                revoke_public_portfolio_copy(row.photo_url)
                # Audit log for legal compliance
                db.execute(
                    text(
                        "INSERT INTO audit_logs "
                        "(id, actor_user_id, action, target_type, target_id, details, created_at) "
                        "VALUES (:id, :actor, 'CONSENT_REVOKED', 'portfolio_photo_consent', "
                        ":target, :details, :now)"
                    ),
                    {
                        "id": str(uuid.uuid4()),
                        "actor": current_user["id"],
                        "target": consent_id,
                        "details": (
                            f"Client revoked consent for photo {photo_id}. "
                            f"Reason: {payload.revocation_reason or 'None'}. "
                            "Public access revoked immediately."
                        ),
                        "now": now,
                    },
                )

            db.commit()

            # Return updated record
            updated_row = db.execute(
                text(_CONSENT_SELECT + " WHERE ppc.id = :id"),
                {"id": consent_id},
            ).fetchone()
            return _row_to_consent_response(updated_row)

        except HTTPException:
            raise
        except Exception:
            db.rollback()
            raise

    # ── In-memory fallback ─────────────────────────────────────────────────
    if consent_id not in CONSENTS_STORE:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Photo consent record not found.",
        )

    consent = CONSENTS_STORE[consent_id]

    # IDENTITY GUARD: verified against server-side user ID
    verify_client_consent_identity(consent["client_id"], current_user)

    now_iso = datetime.now(timezone.utc).isoformat()
    photo_id = consent["photo_id"]
    artist_id = consent["artist_id"]

    # Find the linked photo in the in-memory store
    target_artist = next((a for a in DYNAMIC_ARTISTS if a["id"] == artist_id), None)
    target_photo = None
    if target_artist:
        for p in target_artist.get("portfolio", []):
            if p["id"] == photo_id:
                target_photo = p
                break

    if payload.action == "APPROVE":
        consent["consent_status"] = "APPROVED"
        consent["responded_at"] = now_iso
        if target_photo:
            target_photo["is_public"] = True
            target_photo["consent_status"] = "APPROVED"

    elif payload.action == "REJECT":
        consent["consent_status"] = "REJECTED"
        consent["responded_at"] = now_iso
        if target_photo:
            target_photo["is_public"] = False
            target_photo["consent_status"] = "REJECTED"

    elif payload.action == "REVOKE":
        consent["consent_status"] = "REVOKED"
        consent["revoked_at"] = now_iso
        consent["revocation_reason"] = payload.revocation_reason
        if target_photo:
            # IMMEDIATE removal from public access
            target_photo["is_public"] = False
            target_photo["consent_status"] = "REVOKED"
            revoke_public_portfolio_copy(target_photo.get("media_url", ""))

        AUDIT_LOGS_STORE.append({
            "id": str(uuid.uuid4()),
            "actor_user_id": current_user["id"],
            "action": "CONSENT_REVOKED",
            "target_type": "portfolio_photo_consent",
            "target_id": consent_id,
            "details": (
                f"Client revoked consent for photo {photo_id}. "
                f"Reason: {payload.revocation_reason or 'None'}. "
                "Public access revoked immediately."
            ),
            "created_at": now_iso,
        })

    return PhotoConsentResponse(**consent)
