"""
Booking Requests & Manual Payment Recording Endpoints
Implements the strict 'Client requests; artist accepts or rejects' lifecycle
with server-side authentication and ownership authorization on every endpoint.

SECURITY CONTRACT:
  - Every booking endpoint requires an authenticated user (`get_current_user`).
  - Clients create booking requests for themselves (`client_id = current_user["id"]`).
  - Clients may only view their own bookings and perform client-permitted actions (CANCEL).
  - Artists may only view and manage (ACCEPT / REJECT) bookings assigned to their own
    artist profile (`current_user["artist_profile_id"]`).
  - Manual payment recording is restricted to the booking's owning client, assigned artist,
    or platform ADMIN.
  - In production (ENVIRONMENT=production), in-memory fallback is DISABLED.
"""
import uuid
from datetime import datetime, timezone, date as date_type, time as time_type
from typing import List, Dict, Any, Optional

from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.schemas import (
    BookingCreateRequest,
    BookingResponse,
    BookingActionRequest,
    ManualPaymentCreateRequest,
    ManualPaymentResponse,
)
from app.core.security import get_current_user
from app.data.sample_data import DEMONSTRATION_SAMPLE_ARTISTS
from app.db.session import get_db, require_db_in_production
from app.api.v1.endpoints.artists import _resolve_db, DYNAMIC_ARTISTS

router = APIRouter()

# In-memory storage for development demonstration and offline test execution
IN_MEMORY_BOOKINGS: Dict[str, Dict[str, Any]] = {
    "b0000000-0000-0000-0000-000000000001": {
        "id": "b0000000-0000-0000-0000-000000000001",
        "client_id": "u-client-001",
        "client_name": "မစုမြတ်နိုး (Su Myat Noe)",
        "client_phone": "+959420001122",
        "artist_id": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
        "artist_name": "မေသူအောင် (May Thu Aung Bridal Glam)",
        "service_id": "s1111111-1111-1111-1111-111111111111",
        "service_title": "သတို့သမီး အထူးအလှပြင်ဆင်မှု (မိတ်ကပ် + ဆံထုံး)",
        "appointment_date": "2026-12-05",
        "start_time": "08:30",
        "status": "REQUESTED",
        "total_amount_mmk": 450000,
        "venue_type": "CLIENT_VENUE",
        "venue_address": "နတ်မောက်လမ်း၊ ဗဟန်းမြို့နယ်၊ ရန်ကုန်",
        "client_notes": "မနက်ပိုင်း မင်္ဂလာဦးဆွမ်းကျွေးပွဲအတွက် သဘာဝကျပြီး ရွှေရောင်ဆန်သော မိတ်ကပ်ပုံစံ လိုချင်ပါသည်။",
        "artist_response": None,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
}

IN_MEMORY_PAYMENTS: Dict[str, Dict[str, Any]] = {}


def _is_admin(user: Dict[str, Any]) -> bool:
    return "ADMIN" in user.get("roles", [])


def _verify_booking_participant(
    client_id: str,
    artist_id: str,
    current_user: Dict[str, Any],
) -> None:
    """Allow access only to the booking's client, assigned artist, or ADMIN."""
    if _is_admin(current_user):
        return
    is_client = current_user.get("id") == client_id
    is_artist = (
        current_user.get("artist_profile_id") is not None
        and current_user.get("artist_profile_id") == artist_id
    )
    if not (is_client or is_artist):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: you are not authorized to access this booking.",
        )


def _row_to_booking_response(row) -> BookingResponse:
    return BookingResponse(
        id=str(row.id),
        client_name=row.client_name,
        client_phone=row.client_phone or "",
        artist_id=str(row.artist_id),
        artist_name=row.artist_name,
        service_id=str(row.service_id),
        service_title=row.service_title,
        appointment_date=row.appointment_date.isoformat() if hasattr(row.appointment_date, "isoformat") else str(row.appointment_date),
        start_time=row.start_time.strftime("%H:%M") if hasattr(row.start_time, "strftime") else str(row.start_time),
        status=row.status,
        total_amount_mmk=int(row.total_amount_mmk),
        venue_type=row.venue_type,
        venue_address=row.venue_address,
        client_notes=row.client_notes,
        artist_response=row.artist_response,
        created_at=row.created_at.isoformat() if hasattr(row.created_at, "isoformat") else str(row.created_at),
    )


_BOOKING_SELECT = (
    "SELECT br.id, br.client_id, u.full_name AS client_name, u.phone_number AS client_phone, "
    "br.artist_id, ap.business_name AS artist_name, "
    "br.service_id, s.title_my AS service_title, "
    "br.appointment_date, br.start_time, br.status, br.total_amount_mmk, "
    "br.venue_type, br.venue_address, br.client_notes, br.artist_response, br.created_at "
    "FROM booking_requests br "
    "JOIN users u ON u.id = br.client_id "
    "JOIN artist_profiles ap ON ap.id = br.artist_id "
    "JOIN services s ON s.id = br.service_id"
)


@router.post("/bookings", response_model=BookingResponse, status_code=status.HTTP_201_CREATED, tags=["Bookings"])
def create_booking_request(
    payload: BookingCreateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Optional[Session] = Depends(get_db),
) -> BookingResponse:
    """
    Authenticated client creates an appointment booking request for themselves.
    Initial status is strictly 'REQUESTED'.
    Only APPROVED artists can receive booking requests.
    """
    db = _resolve_db(db)
    require_db_in_production(db)
    client_id = current_user["id"]

    if db:
        try:
            artist_row = db.execute(
                text("SELECT id, business_name, status FROM artist_profiles WHERE id = :id"),
                {"id": payload.artist_id},
            ).fetchone()
            if not artist_row or artist_row.status != "APPROVED":
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Approved artist with ID '{payload.artist_id}' was not found",
                )

            svc_row = db.execute(
                text(
                    "SELECT id, title_my, price_mmk FROM services "
                    "WHERE id = :sid AND artist_id = :aid AND is_active = TRUE"
                ),
                {"sid": payload.service_id, "aid": payload.artist_id},
            ).fetchone()
            if not svc_row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Service ID '{payload.service_id}' not offered by this artist",
                )

            booking_id = str(uuid.uuid4())
            appt_date = date_type.fromisoformat(payload.appointment_date)
            appt_time = time_type.fromisoformat(payload.start_time)

            db.execute(
                text(
                    "INSERT INTO booking_requests "
                    "(id, client_id, artist_id, service_id, appointment_date, start_time, "
                    "status, total_amount_mmk, venue_type, venue_address, client_notes, created_at, updated_at) "
                    "VALUES (:id, :cid, :aid, :sid, :adate, :stime, 'REQUESTED', :total, :vtype, :vaddr, :notes, NOW(), NOW())"
                ),
                {
                    "id": booking_id,
                    "cid": client_id,
                    "aid": payload.artist_id,
                    "sid": payload.service_id,
                    "adate": appt_date,
                    "stime": appt_time,
                    "total": svc_row.price_mmk,
                    "vtype": payload.venue_type,
                    "vaddr": payload.venue_address,
                    "notes": payload.client_notes,
                },
            )
            db.commit()

            row = db.execute(
                text(_BOOKING_SELECT + " WHERE br.id = :id"),
                {"id": booking_id},
            ).fetchone()
            return _row_to_booking_response(row)
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            raise

    # ── In-memory fallback (development only) ──────────────────────────────
    artist_pool = DYNAMIC_ARTISTS or DEMONSTRATION_SAMPLE_ARTISTS
    target_artist = next(
        (a for a in artist_pool if a["id"] == payload.artist_id and a.get("status", "APPROVED") == "APPROVED"),
        None,
    )
    if not target_artist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target artist with ID '{payload.artist_id}' was not found",
        )

    target_service = next(
        (s for s in target_artist.get("services", []) if s["id"] == payload.service_id),
        None,
    )
    if not target_service:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Service ID '{payload.service_id}' not offered by this artist",
        )

    booking_id = str(uuid.uuid4())
    record = {
        "id": booking_id,
        "client_id": client_id,
        "client_name": payload.client_name,
        "client_phone": payload.client_phone,
        "artist_id": target_artist["id"],
        "artist_name": target_artist["business_name"],
        "service_id": target_service["id"],
        "service_title": target_service["title_my"],
        "appointment_date": payload.appointment_date,
        "start_time": payload.start_time,
        "status": "REQUESTED",
        "total_amount_mmk": int(target_service["price_mmk"]),
        "venue_type": payload.venue_type,
        "venue_address": payload.venue_address,
        "client_notes": payload.client_notes,
        "artist_response": None,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    IN_MEMORY_BOOKINGS[booking_id] = record
    return BookingResponse(**record)


@router.get("/bookings", response_model=List[BookingResponse], tags=["Bookings"])
def list_bookings(
    artist_id: Optional[str] = None,
    status_filter: Optional[str] = None,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Optional[Session] = Depends(get_db),
) -> List[BookingResponse]:
    """
    List bookings scoped strictly to the authenticated caller:
    - ADMIN: all bookings (optionally filtered by artist_id)
    - ARTIST: only bookings assigned to their own artist_profile_id
    - CLIENT: only their own bookings (client_id == current_user['id'])
    """
    db = _resolve_db(db)
    require_db_in_production(db)

    owned_artist_id = current_user.get("artist_profile_id")
    is_admin = _is_admin(current_user)

    if artist_id and not is_admin and artist_id != owned_artist_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: you cannot view bookings for another artist.",
        )

    if db:
        sql_parts = [_BOOKING_SELECT, "WHERE 1=1"]
        params: Dict[str, Any] = {}

        if is_admin:
            if artist_id:
                sql_parts.append("AND br.artist_id = :aid")
                params["aid"] = artist_id
        elif owned_artist_id:
            if artist_id:
                sql_parts.append("AND br.artist_id = :aid")
                params["aid"] = owned_artist_id
            else:
                sql_parts.append("AND (br.artist_id = :aid OR br.client_id = :cid)")
                params["aid"] = owned_artist_id
                params["cid"] = current_user["id"]
        else:
            sql_parts.append("AND br.client_id = :cid")
            params["cid"] = current_user["id"]

        if status_filter:
            sql_parts.append("AND br.status = :status")
            params["status"] = status_filter

        sql_parts.append("ORDER BY br.created_at DESC")
        rows = db.execute(text(" ".join(sql_parts)), params).fetchall()
        return [_row_to_booking_response(r) for r in rows]

    items = list(IN_MEMORY_BOOKINGS.values())
    if is_admin:
        if artist_id:
            items = [b for b in items if b["artist_id"] == artist_id]
    elif owned_artist_id:
        if artist_id:
            items = [b for b in items if b["artist_id"] == owned_artist_id]
        else:
            items = [
                b for b in items
                if b["artist_id"] == owned_artist_id or b.get("client_id") == current_user["id"]
            ]
    else:
        items = [b for b in items if b.get("client_id") == current_user["id"]]

    if status_filter:
        items = [b for b in items if b["status"] == status_filter]
    return [BookingResponse(**b) for b in items]


@router.get("/bookings/{booking_id}", response_model=BookingResponse, tags=["Bookings"])
def get_booking(
    booking_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Optional[Session] = Depends(get_db),
) -> BookingResponse:
    """Retrieve a single booking. Restricted to owning client, assigned artist, or ADMIN."""
    db = _resolve_db(db)
    require_db_in_production(db)

    if db:
        row = db.execute(
            text(_BOOKING_SELECT + " WHERE br.id = :id"),
            {"id": booking_id},
        ).fetchone()
        if not row:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking request not found")
        _verify_booking_participant(str(row.client_id), str(row.artist_id), current_user)
        return _row_to_booking_response(row)

    if booking_id not in IN_MEMORY_BOOKINGS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking request not found")
    booking = IN_MEMORY_BOOKINGS[booking_id]
    _verify_booking_participant(booking.get("client_id", ""), booking["artist_id"], current_user)
    return BookingResponse(**booking)


@router.post("/bookings/{booking_id}/action", response_model=BookingResponse, tags=["Bookings"])
def respond_to_booking(
    booking_id: str,
    payload: BookingActionRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Optional[Session] = Depends(get_db),
) -> BookingResponse:
    """
    Authorized booking state transition:
    - ACCEPT / REJECT: assigned artist (or ADMIN) only; booking must be REQUESTED.
    - CANCEL: owning client (or ADMIN) only; booking must be REQUESTED or ACCEPTED.
    """
    db = _resolve_db(db)
    require_db_in_production(db)

    if payload.action == "ACCEPT":
        new_status = "ACCEPTED"
    elif payload.action == "REJECT":
        new_status = "REJECTED"
    elif payload.action == "CANCEL":
        new_status = "CANCELLED"
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported action")

    def _authorize_and_validate_transition(client_id: str, artist_id: str, current_status: str) -> None:
        is_admin = _is_admin(current_user)
        if payload.action in ("ACCEPT", "REJECT"):
            is_assigned_artist = (
                current_user.get("artist_profile_id") is not None
                and current_user.get("artist_profile_id") == artist_id
            )
            if not (is_admin or is_assigned_artist):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only the assigned artist can accept or reject this booking.",
                )
            if current_status != "REQUESTED":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot act on booking with status '{current_status}'. Must be 'REQUESTED'.",
                )
        elif payload.action == "CANCEL":
            is_owning_client = current_user.get("id") == client_id
            if not (is_admin or is_owning_client):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only the owning client can cancel this booking.",
                )
            if current_status not in ("REQUESTED", "ACCEPTED"):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot cancel booking with status '{current_status}'.",
                )

    if db:
        try:
            row = db.execute(
                text("SELECT id, client_id, artist_id, status FROM booking_requests WHERE id = :id"),
                {"id": booking_id},
            ).fetchone()
            if not row:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking request not found")

            _authorize_and_validate_transition(str(row.client_id), str(row.artist_id), row.status)

            db.execute(
                text(
                    "UPDATE booking_requests SET status = :status, artist_response = :resp, updated_at = NOW() "
                    "WHERE id = :id"
                ),
                {"status": new_status, "resp": payload.artist_response, "id": booking_id},
            )
            db.commit()
            updated = db.execute(
                text(_BOOKING_SELECT + " WHERE br.id = :id"),
                {"id": booking_id},
            ).fetchone()
            return _row_to_booking_response(updated)
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            raise

    if booking_id not in IN_MEMORY_BOOKINGS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking request not found")

    booking = IN_MEMORY_BOOKINGS[booking_id]
    _authorize_and_validate_transition(
        booking.get("client_id", ""),
        booking["artist_id"],
        booking["status"],
    )

    booking["status"] = new_status
    booking["artist_response"] = payload.artist_response
    return BookingResponse(**booking)


@router.post("/bookings/manual-payment", response_model=ManualPaymentResponse, status_code=status.HTTP_201_CREATED, tags=["Bookings"])
def record_manual_payment(
    payload: ManualPaymentCreateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Optional[Session] = Depends(get_db),
) -> ManualPaymentResponse:
    """
    Records a manual payment (Cash, KBZPay, WavePay transfer).
    Restricted to the booking's owning client, assigned artist, or ADMIN.
    """
    db = _resolve_db(db)
    require_db_in_production(db)

    if db:
        try:
            booking_row = db.execute(
                text("SELECT id, client_id, artist_id, status FROM booking_requests WHERE id = :id"),
                {"id": payload.booking_id},
            ).fetchone()
            if not booking_row:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target booking not found")

            _verify_booking_participant(str(booking_row.client_id), str(booking_row.artist_id), current_user)

            payment_id = str(uuid.uuid4())
            now_iso = datetime.now(timezone.utc).isoformat()
            db.execute(
                text(
                    "INSERT INTO manual_payment_records "
                    "(id, booking_id, amount_mmk, payment_type, payment_status, payment_method, "
                    "transaction_ref, notes, recorded_at) "
                    "VALUES (:id, :bid, :amount, :ptype, 'MANUALLY_RECORDED', :pmethod, :tref, :notes, NOW())"
                ),
                {
                    "id": payment_id,
                    "bid": payload.booking_id,
                    "amount": payload.amount_mmk,
                    "ptype": payload.payment_type,
                    "pmethod": payload.payment_method,
                    "tref": payload.transaction_ref,
                    "notes": payload.notes,
                },
            )
            if booking_row.status == "ACCEPTED":
                db.execute(
                    text("UPDATE booking_requests SET status = 'CONFIRMED', updated_at = NOW() WHERE id = :id"),
                    {"id": payload.booking_id},
                )
            db.commit()
            return ManualPaymentResponse(
                id=payment_id,
                booking_id=payload.booking_id,
                amount_mmk=payload.amount_mmk,
                payment_type=payload.payment_type,
                payment_status="MANUALLY_RECORDED",
                payment_method=payload.payment_method,
                transaction_ref=payload.transaction_ref,
                notes=payload.notes,
                recorded_at=now_iso,
            )
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            raise

    if payload.booking_id not in IN_MEMORY_BOOKINGS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target booking not found")

    booking = IN_MEMORY_BOOKINGS[payload.booking_id]
    _verify_booking_participant(booking.get("client_id", ""), booking["artist_id"], current_user)

    payment_id = str(uuid.uuid4())
    record = {
        "id": payment_id,
        "booking_id": payload.booking_id,
        "amount_mmk": payload.amount_mmk,
        "payment_type": payload.payment_type,
        "payment_status": "MANUALLY_RECORDED",
        "payment_method": payload.payment_method,
        "transaction_ref": payload.transaction_ref,
        "notes": payload.notes,
        "recorded_at": datetime.now(timezone.utc).isoformat(),
    }

    IN_MEMORY_PAYMENTS[payment_id] = record
    if booking["status"] == "ACCEPTED":
        booking["status"] = "CONFIRMED"

    return ManualPaymentResponse(**record)
