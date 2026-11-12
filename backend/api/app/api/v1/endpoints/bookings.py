"""
Booking Requests & Manual Payment Recording Endpoints
Implements the strict 'Client requests; artist accepts or rejects' lifecycle.
"""
import uuid
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, status

from app.schemas.schemas import (
    BookingCreateRequest,
    BookingResponse,
    BookingActionRequest,
    ManualPaymentCreateRequest,
    ManualPaymentResponse
)
from app.data.sample_data import DEMONSTRATION_SAMPLE_ARTISTS

router = APIRouter()

# In-memory storage for Phase 1 demonstration and automated test execution
IN_MEMORY_BOOKINGS: Dict[str, Dict[str, Any]] = {
    "b0000000-0000-0000-0000-000000000001": {
        "id": "b0000000-0000-0000-0000-000000000001",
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
        "created_at": datetime.now(timezone.utc).isoformat()
    }
}

IN_MEMORY_PAYMENTS: Dict[str, Dict[str, Any]] = {}


@router.post("/bookings", response_model=BookingResponse, status_code=status.HTTP_201_CREATED, tags=["Bookings"])
def create_booking_request(payload: BookingCreateRequest) -> BookingResponse:
    """
    Client creates an appointment booking request.
    Initial status is strictly 'REQUESTED'.
    """
    # Find artist
    target_artist = None
    for a in DEMONSTRATION_SAMPLE_ARTISTS:
        if a["id"] == payload.artist_id:
            target_artist = a
            break
            
    if not target_artist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target artist with ID '{payload.artist_id}' was not found"
        )

    # Find service
    target_service = None
    for s in target_artist.get("services", []):
        if s["id"] == payload.service_id:
            target_service = s
            break

    if not target_service:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Service ID '{payload.service_id}' not offered by this artist"
        )

    booking_id = str(uuid.uuid4())
    record = {
        "id": booking_id,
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
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    IN_MEMORY_BOOKINGS[booking_id] = record
    return BookingResponse(**record)


@router.get("/bookings", response_model=List[BookingResponse], tags=["Bookings"])
def list_bookings(
    artist_id: Optional[str] = None,
    status_filter: Optional[str] = None
) -> List[BookingResponse]:
    """
    List bookings with artist-level isolation filtering.
    """
    items = list(IN_MEMORY_BOOKINGS.values())
    if artist_id:
        items = [b for b in items if b["artist_id"] == artist_id]
    if status_filter:
        items = [b for b in items if b["status"] == status_filter]
        
    return [BookingResponse(**b) for b in items]


@router.get("/bookings/{booking_id}", response_model=BookingResponse, tags=["Bookings"])
def get_booking(booking_id: str) -> BookingResponse:
    if booking_id not in IN_MEMORY_BOOKINGS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking request not found")
    return BookingResponse(**IN_MEMORY_BOOKINGS[booking_id])


@router.post("/bookings/{booking_id}/action", response_model=BookingResponse, tags=["Bookings"])
def respond_to_booking(booking_id: str, payload: BookingActionRequest) -> BookingResponse:
    """
    Artist accepts or rejects the client's booking request.
    Strictly follows 'Client requests; artist accepts or rejects'.
    """
    if booking_id not in IN_MEMORY_BOOKINGS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking request not found")

    booking = IN_MEMORY_BOOKINGS[booking_id]
    if booking["status"] != "REQUESTED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot act on booking with status '{booking['status']}'. Must be 'REQUESTED'."
        )

    if payload.action == "ACCEPT":
        booking["status"] = "ACCEPTED"
    elif payload.action == "REJECT":
        booking["status"] = "REJECTED"

    booking["artist_response"] = payload.artist_response
    return BookingResponse(**booking)


@router.post("/bookings/manual-payment", response_model=ManualPaymentResponse, status_code=status.HTTP_201_CREATED, tags=["Bookings"])
def record_manual_payment(payload: ManualPaymentCreateRequest) -> ManualPaymentResponse:
    """
    Records a manual payment (Cash, KBZPay, WavePay transfer) in Phase 1.
    """
    if payload.booking_id not in IN_MEMORY_BOOKINGS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target booking not found")

    booking = IN_MEMORY_BOOKINGS[payload.booking_id]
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
        "recorded_at": datetime.now(timezone.utc).isoformat()
    }

    IN_MEMORY_PAYMENTS[payment_id] = record
    
    # Update booking status to CONFIRMED if accepted and deposit recorded
    if booking["status"] == "ACCEPTED":
        booking["status"] = "CONFIRMED"

    return ManualPaymentResponse(**record)
