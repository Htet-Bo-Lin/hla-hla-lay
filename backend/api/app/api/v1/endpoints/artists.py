"""
Artist Profiles, Discovery, Registration, and Social Profile Management

SECURITY RULES:
  - Only APPROVED artists appear in public discovery.
  - Artists can only manage their own workspace (tenant isolation enforced by require_artist_access).
  - Client photos default to is_public=False and require explicit client consent.
  - Social media links default is_verified=False; never auto-verified.

DATABASE STRATEGY:
  - When a PostgreSQL database is available (DATABASE_SYNC_URL configured),
    all operations persist to the `artist_profiles`, `artist_applications`,
    `artist_social_links`, `artist_portfolio_photos`, and related tables.
  - When the database is unavailable (development without running PostgreSQL),
    operations fall back to the in-memory stores seeded from sample_data.py.
  - In production, the in-memory fallback is DISABLED.
"""
import re
import uuid
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, Query, HTTPException, status, Depends
from fastapi.params import Depends as _DependsType
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.schemas import (
    ArtistProfileResponse,
    ArtistApplicationCreateRequest,
    ArtistApplicationResponse,
    SocialLinkCreateRequest,
    SocialLinkResponse,
    PortfolioPhotoCreateRequest,
    PortfolioPhotoResponse
)
from app.data.sample_data import (
    DEMONSTRATION_SAMPLE_ARTISTS,
    OFFICIAL_MYANMAR_LOCATIONS,
    CANONICAL_PORTFOLIO_CATEGORIES,
    INITIAL_DEMO_APPLICATIONS,
    INITIAL_DEMO_CONSENTS,
    INITIAL_AUDIT_LOGS
)
from app.core.security import (
    get_current_user,
    get_optional_current_user,
    require_role,
    require_artist_access,
)
from app.db.session import get_db, require_db_in_production
from app.services.storage import create_signed_upload_url, create_signed_read_url

router = APIRouter()


def _resolve_db(db) -> Optional[Session]:
    """
    Normalize the db parameter for endpoints that can be called both via
    FastAPI dependency injection (HTTP) and directly in automated tests.

    When called directly in tests, FastAPI does NOT resolve Depends() — the
    parameter receives the Depends object itself. This helper detects that
    case and returns None so the endpoint falls back to the in-memory store.
    """
    from fastapi.params import Depends as _DependsType
    if isinstance(db, _DependsType) or db is None:
        return None
    return db

# ── In-memory fallback stores (development / test without a database) ─────────
# These are intentionally module-level so tests can inspect and reset them.
DYNAMIC_ARTISTS: List[Dict[str, Any]] = list(DEMONSTRATION_SAMPLE_ARTISTS)
APPLICATIONS_STORE: Dict[str, Dict[str, Any]] = {
    app["id"]: app for app in INITIAL_DEMO_APPLICATIONS
}
CONSENTS_STORE: Dict[str, Dict[str, Any]] = {
    c["id"]: c for c in INITIAL_DEMO_CONSENTS
}
AUDIT_LOGS_STORE: List[Dict[str, Any]] = list(INITIAL_AUDIT_LOGS)

# ── URL validation regex for social platforms ─────────────────────────────────
SOCIAL_URL_PATTERNS = {
    "INSTAGRAM": re.compile(r"^https?://(www\.)?instagram\.com/[A-Za-z0-9_.-]+/?$"),
    "FACEBOOK": re.compile(r"^https?://(www\.)?facebook\.com/[A-Za-z0-9_.-]+/?$"),
    "TIKTOK": re.compile(r"^https?://(www\.)?tiktok\.com/@[A-Za-z0-9_.-]+/?$"),
    "YOUTUBE": re.compile(r"^https?://(www\.)?youtube\.com/(@[A-Za-z0-9_.-]+|channel/[A-Za-z0-9_-]+)/?$"),
    "WEBSITE": re.compile(r"^https?://[A-Za-z0-9_.-]+(?:\.[a-zA-Z]{2,})+(/.*)?$"),
    "OTHER": re.compile(r"^https?://.+$"),
}


# ── Helper: map a DB row to the dict shape expected by ArtistProfileResponse ──
def _db_row_to_artist_dict(conn, artist_id: str) -> Optional[Dict[str, Any]]:
    """Assembles a full artist dict from the database including services, social links, portfolio."""
    row = conn.execute(
        text(
            "SELECT ap.id, ap.business_name, ap.slug, ap.status, ap.bio_my, ap.bio_en, "
            "ap.experience_years, ap.township_pcode, lm.name_my AS township_name_my, "
            "lm.region_my AS region_name_my, ap.studio_address, ap.cover_photo_url, "
            "ap.travels_to_client, ap.is_verified, ap.is_sample, "
            "ap.rating_average, ap.total_reviews "
            "FROM artist_profiles ap "
            "JOIN locations_myanmar lm ON lm.pcode = ap.township_pcode "
            "WHERE ap.id = :id"
        ),
        {"id": artist_id},
    ).fetchone()
    if not row:
        return None

    services = conn.execute(
        text(
            "SELECT s.id, s.category_id, s.title_my, s.title_en, "
            "s.price_mmk, s.duration_minutes, s.includes_hair "
            "FROM services s WHERE s.artist_id = :id AND s.is_active = TRUE"
        ),
        {"id": artist_id},
    ).fetchall()

    social_links = conn.execute(
        text(
            "SELECT id, artist_id, platform, url, display_name, is_verified, sort_order "
            "FROM artist_social_links WHERE artist_id = :id ORDER BY sort_order"
        ),
        {"id": artist_id},
    ).fetchall()

    portfolio = conn.execute(
        text(
            "SELECT id, artist_id, category_id, media_url, thumbnail_url, "
            "caption_my, caption_en, service_tags, is_client_photo, client_id, "
            "booking_id, is_public, is_featured, sort_order, "
            "created_at "
            "FROM artist_portfolio_photos WHERE artist_id = :id ORDER BY sort_order"
        ),
        {"id": artist_id},
    ).fetchall()

    # Fetch consent statuses for portfolio photos
    consent_map: Dict[str, str] = {}
    if portfolio:
        photo_ids = [str(p.id) for p in portfolio]
        consents = conn.execute(
            text(
                "SELECT photo_id, consent_status FROM portfolio_photo_consents "
                "WHERE photo_id = ANY(:ids)"
            ),
            {"ids": photo_ids},
        ).fetchall()
        consent_map = {str(c.photo_id): c.consent_status for c in consents}

    # Calculate starting price
    prices = [int(s.price_mmk) for s in services] if services else [0]
    starting_price = min(prices) if prices else 0

    return {
        "id": str(row.id),
        "business_name": row.business_name,
        "slug": row.slug,
        "status": row.status,
        "bio_my": row.bio_my,
        "bio_en": row.bio_en,
        "experience_years": row.experience_years,
        "township_pcode": row.township_pcode,
        "township_name_my": row.township_name_my,
        "region_name_my": row.region_name_my,
        "studio_address": row.studio_address,
        "cover_photo_url": row.cover_photo_url,
        "travels_to_client": row.travels_to_client,
        "is_verified": row.is_verified,
        "is_sample": row.is_sample,
        "sample_notice_my": None,
        "rating_average": float(row.rating_average),
        "total_reviews": row.total_reviews,
        "starting_price_mmk": starting_price,
        "avatar_url": None,
        "services": [
            {
                "id": str(s.id),
                "category_id": s.category_id,
                "title_my": s.title_my,
                "title_en": s.title_en,
                "price_mmk": int(s.price_mmk),
                "duration_minutes": s.duration_minutes,
                "includes_hair": s.includes_hair,
            }
            for s in services
        ],
        "social_links": [
            {
                "id": str(sl.id),
                "artist_id": str(sl.artist_id),
                "platform": sl.platform,
                "url": sl.url,
                "display_name": sl.display_name,
                "is_verified": sl.is_verified,
                "sort_order": sl.sort_order,
            }
            for sl in social_links
        ],
        "portfolio": [
            {
                "id": str(p.id),
                "artist_id": str(p.artist_id),
                "category_id": p.category_id,
                "media_url": p.media_url,
                "thumbnail_url": p.thumbnail_url,
                "caption_my": p.caption_my,
                "caption_en": p.caption_en,
                "service_tags": p.service_tags,
                "is_client_photo": p.is_client_photo,
                "client_id": str(p.client_id) if p.client_id else None,
                "booking_id": str(p.booking_id) if p.booking_id else None,
                "is_public": p.is_public,
                "is_featured": p.is_featured,
                "sort_order": p.sort_order,
                "consent_status": consent_map.get(str(p.id)),
                "created_at": p.created_at.isoformat() if hasattr(p.created_at, "isoformat") else str(p.created_at),
            }
            for p in portfolio
        ],
    }


def _filter_public_portfolio(artist: Dict[str, Any]) -> Dict[str, Any]:
    """Strip out client photos that have not been explicitly consent-approved."""
    copy = dict(artist)
    copy["portfolio"] = [
        p for p in copy.get("portfolio", [])
        if not p.get("is_client_photo", False)
        or (p.get("is_public", False) and p.get("consent_status") == "APPROVED")
    ]
    return copy


# ── Public endpoints ──────────────────────────────────────────────────────────

@router.get("/artists", response_model=List[ArtistProfileResponse], tags=["Artists"])
def search_artists(
    township_pcode: Optional[str] = None,
    category_id: Optional[str] = None,
    max_price_mmk: Optional[int] = None,
    query: Optional[str] = None,
    db: Optional[Session] = Depends(get_db),
) -> List[ArtistProfileResponse]:
    """
    Public artist search & discovery.
    HARD SECURITY CONSTRAINT: Only artists with status == 'APPROVED' appear.
    """
    db = _resolve_db(db)
    require_db_in_production(db)
    if db:
        # ── Database path ──────────────────────────────────────────────────
        try:
            sql = text(
                "SELECT ap.id FROM artist_profiles ap "
                "JOIN locations_myanmar lm ON lm.pcode = ap.township_pcode "
                "WHERE ap.status = 'APPROVED' "
                + ("AND ap.township_pcode = :tp " if township_pcode else "")
                + ("AND ap.id IN (SELECT s.artist_id FROM services s WHERE s.category_id = :cat) " if category_id else "")
                + ("AND ap.id IN ("
                   "SELECT s2.artist_id FROM services s2 WHERE s2.price_mmk <= :maxp) " if max_price_mmk else "")
                + ("AND (LOWER(ap.business_name) LIKE :q "
                   "OR LOWER(ap.bio_my) LIKE :q "
                   "OR LOWER(COALESCE(ap.bio_en,'')) LIKE :q "
                   "OR LOWER(lm.name_my) LIKE :q) " if query else "")
            )
            params: Dict[str, Any] = {}
            if township_pcode:
                params["tp"] = township_pcode
            if category_id:
                params["cat"] = category_id
            if max_price_mmk:
                params["maxp"] = max_price_mmk
            if query:
                params["q"] = f"%{query.lower()}%"

            rows = db.execute(sql, params).fetchall()
            artists = []
            for row in rows:
                artist_dict = _db_row_to_artist_dict(db, str(row.id))
                if artist_dict:
                    artists.append(_filter_public_portfolio(artist_dict))
            return [ArtistProfileResponse(**a) for a in artists]
        except Exception:
            db.rollback()
            raise

    # ── In-memory fallback ─────────────────────────────────────────────────
    results = [a for a in DYNAMIC_ARTISTS if a.get("status") == "APPROVED"]

    if township_pcode and isinstance(township_pcode, str):
        results = [a for a in results if a.get("township_pcode") == township_pcode]
    if category_id and isinstance(category_id, str):
        results = [
            a for a in results
            if any(svc.get("category_id") == category_id for svc in a.get("services", []))
        ]
    if max_price_mmk and isinstance(max_price_mmk, (int, float)):
        results = [a for a in results if a.get("starting_price_mmk", 0) <= max_price_mmk]
    if query and isinstance(query, str):
        q = query.lower()
        results = [
            a for a in results
            if q in a.get("business_name", "").lower()
            or q in a.get("bio_my", "").lower()
            or q in a.get("township_name_my", "").lower()
            or q in (a.get("bio_en") or "").lower()
        ]

    return [ArtistProfileResponse(**_filter_public_portfolio(a)) for a in results]


@router.get("/artists/{artist_id}", response_model=ArtistProfileResponse, tags=["Artists"])
def get_artist_detail(
    artist_id: str,
    db: Optional[Session] = Depends(get_db),
) -> ArtistProfileResponse:
    """
    Retrieve a single public artist profile.
    HARD SECURITY CONSTRAINT: Only artists with status == 'APPROVED' are publicly visible.
    Only consent-approved client photos are shown publicly.
    """
    db = _resolve_db(db)
    require_db_in_production(db)
    if db:
        try:
            artist_dict = _db_row_to_artist_dict(db, artist_id)
            if not artist_dict:
                # Try by slug
                row = db.execute(
                    text("SELECT id FROM artist_profiles WHERE slug = :slug AND status = 'APPROVED'"),
                    {"slug": artist_id},
                ).fetchone()
                if row:
                    artist_dict = _db_row_to_artist_dict(db, str(row.id))
            if artist_dict and artist_dict.get("status") == "APPROVED":
                return ArtistProfileResponse(**_filter_public_portfolio(artist_dict))
        except Exception:
            db.rollback()
            raise

    # ── In-memory fallback ─────────────────────────────────────────────────
    for artist in DYNAMIC_ARTISTS:
        if (artist["id"] == artist_id or artist.get("slug") == artist_id) and artist.get("status") == "APPROVED":
            return ArtistProfileResponse(**_filter_public_portfolio(dict(artist)))

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Artist '{artist_id}' not found.",
    )


# ── Artist registration ───────────────────────────────────────────────────────

@router.post(
    "/artists/register",
    response_model=ArtistApplicationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Artists"],
)
def register_artist_application(
    payload: ArtistApplicationCreateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Optional[Session] = Depends(get_db),
) -> ArtistApplicationResponse:
    """
    Artist self-registration.
    Creates a profile with status PENDING_REVIEW.
    Does NOT appear in public search until admin approval.
    """
    db = _resolve_db(db)
    require_db_in_production(db)
    # Validate township against official MIMU list
    township = next(
        (t for t in OFFICIAL_MYANMAR_LOCATIONS if t["pcode"] == payload.township_pcode),
        None,
    )
    if not township:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid Myanmar township PCode: '{payload.township_pcode}'",
        )

    artist_id = str(uuid.uuid4())
    app_id = str(uuid.uuid4())
    slug = (
        payload.business_name.lower()
        .replace(" ", "-")
        .replace("(", "")
        .replace(")", "")[:50]
        + f"-{str(uuid.uuid4())[:4]}"
    )
    now_iso = datetime.now(timezone.utc).isoformat()

    if db:
        # ── Database path ──────────────────────────────────────────────────
        try:
            db.execute(
                text(
                    "INSERT INTO artist_profiles "
                    "(id, user_id, business_name, slug, status, bio_my, bio_en, "
                    "experience_years, township_pcode, studio_address, cover_photo_url, "
                    "travels_to_client, is_verified, is_sample, "
                    "rating_average, total_reviews, created_at, updated_at) "
                    "VALUES (:id, :user_id, :business_name, :slug, 'PENDING_REVIEW', "
                    ":bio_my, :bio_en, :exp, :tp, :addr, :cover, TRUE, FALSE, FALSE, "
                    "0.00, 0, NOW(), NOW())"
                ),
                {
                    "id": artist_id,
                    "user_id": current_user["id"],
                    "business_name": payload.business_name,
                    "slug": slug,
                    "bio_my": payload.bio_my,
                    "bio_en": payload.bio_en,
                    "exp": payload.experience_years,
                    "tp": township["pcode"],
                    "addr": payload.studio_address,
                    "cover": payload.cover_photo_url,
                },
            )
            db.execute(
                text(
                    "INSERT INTO artist_applications "
                    "(id, artist_id, user_id, status, nrc_or_id_document_url, "
                    "submitted_experience_years, portfolio_sample_urls, submitted_at) "
                    "VALUES (:id, :artist_id, :user_id, 'PENDING_REVIEW', "
                    ":nrc, :exp, :portfolio, NOW())"
                ),
                {
                    "id": app_id,
                    "artist_id": artist_id,
                    "user_id": current_user["id"],
                    "nrc": payload.nrc_or_id_document_url,
                    "exp": payload.experience_years,
                    "portfolio": payload.portfolio_sample_urls,
                },
            )
            db.execute(
                text(
                    "INSERT INTO audit_logs "
                    "(id, actor_user_id, action, target_type, target_id, details, created_at) "
                    "VALUES (:id, :actor, 'ARTIST_APPLICATION_SUBMITTED', "
                    "'artist_application', :target, :details, NOW())"
                ),
                {
                    "id": str(uuid.uuid4()),
                    "actor": current_user["id"],
                    "target": app_id,
                    "details": f"Application submitted by {payload.full_name} for '{payload.business_name}'",
                },
            )
            db.commit()
        except Exception:
            db.rollback()
            raise

    # ── In-memory fallback (also updates in-memory when db path runs) ──────
    new_artist = {
        "id": artist_id,
        "business_name": payload.business_name,
        "slug": slug,
        "status": "PENDING_REVIEW",
        "bio_my": payload.bio_my,
        "bio_en": payload.bio_en,
        "experience_years": payload.experience_years,
        "township_pcode": township["pcode"],
        "township_name_my": township["name_my"],
        "region_name_my": township["region_my"],
        "studio_address": payload.studio_address,
        "cover_photo_url": payload.cover_photo_url,
        "avatar_url": payload.profile_photo_url,
        "travels_to_client": True,
        "is_verified": False,
        "is_sample": False,
        "rating_average": 0.0,
        "total_reviews": 0,
        "starting_price_mmk": 100000,
        "services": [],
        "social_links": [],
        "portfolio": [],
    }
    DYNAMIC_ARTISTS.append(new_artist)

    new_application = {
        "id": app_id,
        "artist_id": artist_id,
        "user_id": current_user["id"],
        "status": "PENDING_REVIEW",
        "full_name": payload.full_name,
        "phone_number": payload.phone_number,
        "email": payload.email,
        "business_name": payload.business_name,
        "township_pcode": township["pcode"],
        "township_name_my": township["name_my"],
        "experience_years": payload.experience_years,
        "bio_my": payload.bio_my,
        "nrc_or_id_document_url": payload.nrc_or_id_document_url,
        "portfolio_sample_urls": payload.portfolio_sample_urls,
        "admin_reviewer_id": None,
        "admin_decision_notes": None,
        "submitted_at": now_iso,
        "reviewed_at": None,
    }
    APPLICATIONS_STORE[app_id] = new_application

    AUDIT_LOGS_STORE.append({
        "id": str(uuid.uuid4()),
        "actor_user_id": current_user["id"],
        "action": "ARTIST_APPLICATION_SUBMITTED",
        "target_type": "artist_application",
        "target_id": app_id,
        "details": f"Application submitted by {payload.full_name} for '{payload.business_name}'",
        "created_at": now_iso,
    })

    return ArtistApplicationResponse(**new_application)


# ── Social links ──────────────────────────────────────────────────────────────

@router.post(
    "/artists/{artist_id}/social-links",
    response_model=SocialLinkResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Artists"],
)
def add_artist_social_link(
    artist_id: str,
    payload: SocialLinkCreateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Optional[Session] = Depends(get_db),
) -> SocialLinkResponse:
    """
    Add a social media profile link.
    is_verified MUST default to False — links are never auto-verified.
    """
    db = _resolve_db(db)
    require_db_in_production(db)
    require_artist_access(artist_id, current_user)

    # Validate URL format
    pattern = SOCIAL_URL_PATTERNS.get(payload.platform)
    if pattern and not pattern.match(payload.url):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid URL format for {payload.platform}. Example: https://instagram.com/your_handle",
        )

    link_id = str(uuid.uuid4())
    display_name = payload.display_name or payload.url.split("/")[-1]

    if db:
        try:
            # Verify artist exists in DB
            row = db.execute(
                text("SELECT id FROM artist_profiles WHERE id = :id"),
                {"id": artist_id},
            ).fetchone()
            if not row:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Artist not found")

            sort_order = db.execute(
                text("SELECT COUNT(*) FROM artist_social_links WHERE artist_id = :id"),
                {"id": artist_id},
            ).scalar() or 0

            db.execute(
                text(
                    "INSERT INTO artist_social_links "
                    "(id, artist_id, platform, url, display_name, is_verified, sort_order) "
                    "VALUES (:id, :artist_id, :platform, :url, :display_name, FALSE, :sort_order)"
                ),
                {
                    "id": link_id,
                    "artist_id": artist_id,
                    "platform": payload.platform,
                    "url": payload.url,
                    "display_name": display_name,
                    "sort_order": sort_order + 1,
                },
            )
            db.commit()

            return SocialLinkResponse(
                id=link_id,
                artist_id=artist_id,
                platform=payload.platform,
                url=payload.url,
                display_name=display_name,
                is_verified=False,
                sort_order=sort_order + 1,
            )
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            raise

    # ── In-memory fallback ─────────────────────────────────────────────────
    target_artist = next((a for a in DYNAMIC_ARTISTS if a["id"] == artist_id), None)
    if not target_artist:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Artist not found")

    sort_order = len(target_artist.get("social_links", [])) + 1
    social_link = {
        "id": link_id,
        "artist_id": artist_id,
        "platform": payload.platform,
        "url": payload.url,
        "display_name": display_name,
        "is_verified": False,  # Strict: never auto-verified
        "sort_order": sort_order,
    }
    target_artist.setdefault("social_links", []).append(social_link)
    return SocialLinkResponse(**social_link)


@router.delete(
    "/artists/{artist_id}/social-links/{link_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Artists"],
)
def delete_artist_social_link(
    artist_id: str,
    link_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Optional[Session] = Depends(get_db),
):
    """Delete a social media link."""
    db = _resolve_db(db)
    require_db_in_production(db)
    require_artist_access(artist_id, current_user)

    if db:
        try:
            result = db.execute(
                text(
                    "DELETE FROM artist_social_links "
                    "WHERE id = :id AND artist_id = :artist_id"
                ),
                {"id": link_id, "artist_id": artist_id},
            )
            db.commit()
            if result.rowcount == 0:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Social link not found")
            return None
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            raise

    # ── In-memory fallback ─────────────────────────────────────────────────
    target_artist = next((a for a in DYNAMIC_ARTISTS if a["id"] == artist_id), None)
    if not target_artist:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Artist not found")
    target_artist["social_links"] = [
        lnk for lnk in target_artist.get("social_links", []) if lnk["id"] != link_id
    ]
    return None


# ── Portfolio photos ──────────────────────────────────────────────────────────

@router.post(
    "/artists/{artist_id}/portfolio",
    response_model=PortfolioPhotoResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Artists"],
)
def upload_portfolio_photo(
    artist_id: str,
    payload: PortfolioPhotoCreateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Optional[Session] = Depends(get_db),
) -> PortfolioPhotoResponse:
    """
    Upload a portfolio photograph.
    PRIVACY: If is_client_photo=True, the photo is stored privately
    (is_public=False, consent_status=PENDING) until the client explicitly approves.
    """
    db = _resolve_db(db)
    require_db_in_production(db)
    require_artist_access(artist_id, current_user)

    is_client = payload.is_client_photo
    photo_id = str(uuid.uuid4())
    now_iso = datetime.now(timezone.utc).isoformat()

    if db:
        try:
            row = db.execute(
                text("SELECT id, business_name FROM artist_profiles WHERE id = :id"),
                {"id": artist_id},
            ).fetchone()
            if not row:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Artist not found")

            sort_order = db.execute(
                text("SELECT COUNT(*) FROM artist_portfolio_photos WHERE artist_id = :id"),
                {"id": artist_id},
            ).scalar() or 0

            db.execute(
                text(
                    "INSERT INTO artist_portfolio_photos "
                    "(id, artist_id, category_id, media_url, thumbnail_url, caption_my, caption_en, "
                    "service_tags, is_client_photo, client_id, booking_id, "
                    "is_public, is_featured, sort_order, created_at) "
                    "VALUES (:id, :artist_id, :cat, :url, :thumb, :cap_my, :cap_en, "
                    ":tags, :is_client, :client_id, :booking_id, "
                    ":is_public, :is_featured, :sort_order, NOW())"
                ),
                {
                    "id": photo_id,
                    "artist_id": artist_id,
                    "cat": payload.category_id,
                    "url": payload.media_url,
                    "thumb": payload.thumbnail_url,
                    "cap_my": payload.caption_my,
                    "cap_en": payload.caption_en,
                    "tags": payload.service_tags,
                    "is_client": is_client,
                    "client_id": payload.client_id if is_client else None,
                    "booking_id": payload.booking_id,
                    "is_public": not is_client,  # Private if client photo
                    "is_featured": payload.is_featured,
                    "sort_order": sort_order + 1,
                },
            )

            if is_client and payload.client_id:
                consent_id = str(uuid.uuid4())
                db.execute(
                    text(
                        "INSERT INTO portfolio_photo_consents "
                        "(id, photo_id, artist_id, client_id, booking_id, consent_status, "
                        "consent_version, policy_reference, secure_token, requested_at) "
                        "VALUES (:id, :photo_id, :artist_id, :client_id, :booking_id, 'PENDING', "
                        "'v1.0-2026', 'Myanmar Beauty & Client Image Privacy Policy 2026', "
                        ":token, NOW())"
                    ),
                    {
                        "id": consent_id,
                        "photo_id": photo_id,
                        "artist_id": artist_id,
                        "client_id": payload.client_id,
                        "booking_id": payload.booking_id,
                        "token": f"token-{uuid.uuid4().hex[:16]}",
                    },
                )
            db.commit()

            return PortfolioPhotoResponse(
                id=photo_id,
                artist_id=artist_id,
                category_id=payload.category_id,
                media_url=payload.media_url,
                thumbnail_url=payload.thumbnail_url,
                caption_my=payload.caption_my,
                caption_en=payload.caption_en,
                service_tags=payload.service_tags,
                is_client_photo=is_client,
                client_id=payload.client_id,
                booking_id=payload.booking_id,
                is_public=not is_client,
                is_featured=payload.is_featured,
                sort_order=sort_order + 1,
                consent_status="PENDING" if is_client else None,
                created_at=now_iso,
            )
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            raise

    # ── In-memory fallback ─────────────────────────────────────────────────
    target_artist = next((a for a in DYNAMIC_ARTISTS if a["id"] == artist_id), None)
    if not target_artist:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Artist not found")

    sort_order = len(target_artist.get("portfolio", [])) + 1
    photo_record = {
        "id": photo_id,
        "artist_id": artist_id,
        "category_id": payload.category_id,
        "media_url": payload.media_url,
        "thumbnail_url": payload.thumbnail_url,
        "caption_my": payload.caption_my,
        "caption_en": payload.caption_en,
        "service_tags": payload.service_tags,
        "is_client_photo": is_client,
        "client_id": payload.client_id,
        "booking_id": payload.booking_id,
        "is_public": not is_client,  # Private if client photo
        "is_featured": payload.is_featured,
        "sort_order": sort_order,
        "consent_status": "PENDING" if is_client else None,
        "created_at": now_iso,
    }
    target_artist.setdefault("portfolio", []).append(photo_record)

    if is_client and payload.client_id:
        consent_id = str(uuid.uuid4())
        CONSENTS_STORE[consent_id] = {
            "id": consent_id,
            "photo_id": photo_id,
            "photo_url": payload.media_url,
            "artist_id": artist_id,
            "artist_name": target_artist["business_name"],
            "client_id": payload.client_id,
            "client_name": "Client",
            "booking_id": payload.booking_id,
            "consent_status": "PENDING",
            "consent_version": "v1.0-2026",
            "policy_reference": "Myanmar Beauty & Client Image Privacy Policy 2026",
            "secure_token": f"token-{uuid.uuid4().hex[:16]}",
            "requested_at": now_iso,
            "responded_at": None,
            "revoked_at": None,
            "revocation_reason": None,
        }

    return PortfolioPhotoResponse(**photo_record)


@router.post("/artists/{artist_id}/portfolio/upload-url", tags=["Artists", "Storage"])
def request_portfolio_upload_url(
    artist_id: str,
    filename: str = Query(..., min_length=1, max_length=200),
    is_client_photo: bool = Query(True),
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """
    Issues a server-authorized Supabase Storage upload URL.
    Client photos are strictly routed to the private bucket (`private-client-photos`).
    """
    require_artist_access(artist_id, current_user)
    return create_signed_upload_url(
        artist_id=artist_id,
        filename=filename,
        is_client_photo=is_client_photo,
    )


@router.get("/artists/{artist_id}/portfolio/{photo_id}/access-url", tags=["Artists", "Storage"])
def get_portfolio_photo_access_url(
    artist_id: str,
    photo_id: str,
    current_user: Optional[Dict[str, Any]] = Depends(get_optional_current_user),
    db: Optional[Session] = Depends(get_db),
) -> Dict[str, Any]:
    """
    Server-authorized access gate for portfolio photographs.
    - Public/consent-approved photos on APPROVED artists return a signed/public URL.
    - Private or revoked client photos are STRICTLY blocked (HTTP 403) unless
      the caller is the owning artist, the depicted client, or an ADMIN.
    """
    db = _resolve_db(db)
    require_db_in_production(db)

    photo_data: Optional[Dict[str, Any]] = None
    artist_status: Optional[str] = None

    if db:
        row = db.execute(
            text(
                "SELECT p.id, p.artist_id, p.media_url, p.is_client_photo, p.client_id, "
                "p.is_public, ap.status AS artist_status, ppc.consent_status "
                "FROM artist_portfolio_photos p "
                "JOIN artist_profiles ap ON ap.id = p.artist_id "
                "LEFT JOIN portfolio_photo_consents ppc ON ppc.photo_id = p.id "
                "WHERE p.id = :pid AND p.artist_id = :aid"
            ),
            {"pid": photo_id, "aid": artist_id},
        ).fetchone()
        if row:
            artist_status = row.artist_status
            photo_data = {
                "id": str(row.id),
                "artist_id": str(row.artist_id),
                "media_url": row.media_url,
                "is_client_photo": row.is_client_photo,
                "client_id": str(row.client_id) if row.client_id else None,
                "is_public": row.is_public,
                "consent_status": row.consent_status,
            }
    else:
        target_artist = next((a for a in DYNAMIC_ARTISTS if a["id"] == artist_id), None)
        if target_artist:
            artist_status = target_artist.get("status")
            photo_data = next(
                (p for p in target_artist.get("portfolio", []) if p["id"] == photo_id),
                None,
            )

    if not photo_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Portfolio photo not found.")

    is_publicly_approved = (
        artist_status == "APPROVED"
        and photo_data.get("is_public", False)
        and (not photo_data.get("is_client_photo", False) or photo_data.get("consent_status") == "APPROVED")
    )

    if not is_publicly_approved:
        if not current_user:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: photograph is private or consent has not been granted.",
            )
        user_roles = current_user.get("roles", [])
        is_admin = "ADMIN" in user_roles
        is_owner_artist = current_user.get("artist_profile_id") == artist_id
        is_depicted_client = photo_data.get("client_id") == current_user.get("id")
        if not (is_admin or is_owner_artist or is_depicted_client):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: you are not authorized to view this private photograph.",
            )

    signed = create_signed_read_url(photo_data["media_url"], expires_in_seconds=300)
    return {
        "photo_id": photo_id,
        "is_public": is_publicly_approved,
        **signed,
    }
