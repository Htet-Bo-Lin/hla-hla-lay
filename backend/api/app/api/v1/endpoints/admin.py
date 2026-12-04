"""
Platform Admin Endpoints
Artist Application Review, Verification, and Audit Logging.
Protected strictly by ADMIN role authorization.

SECURITY: All endpoints require ADMIN role, which is fetched from the database
user_roles table — never from the JWT payload.

DATABASE STRATEGY: Operations persist to `artist_applications`, `artist_profiles`,
and `audit_logs` tables when the database is available.
In-memory fallback for development without a running database.
"""
import uuid
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, HTTPException, status, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.schemas import (
    ArtistApplicationResponse,
    AdminApplicationDecisionRequest,
    AuditLogResponse,
)
from app.core.security import get_current_user, require_role
from app.db.session import get_db, require_db_in_production
from app.api.v1.endpoints.artists import (
    APPLICATIONS_STORE,
    DYNAMIC_ARTISTS,
    AUDIT_LOGS_STORE,
    _resolve_db,
)

router = APIRouter()


@router.get("/admin/applications", response_model=List[ArtistApplicationResponse], tags=["Admin"])
def list_artist_applications(
    status_filter: Optional[str] = Query(None, description="Filter by status"),
    current_user: Dict[str, Any] = Depends(require_role(["ADMIN"])),
    db: Optional[Session] = Depends(get_db),
) -> List[ArtistApplicationResponse]:
    """
    Admin review queue for incoming artist applications.
    Requires ADMIN role (resolved from database, not JWT claims).
    """
    db = _resolve_db(db)
    require_db_in_production(db)
    if db:
        try:
            sql_parts = [
                "SELECT aa.id, aa.artist_id, aa.user_id, aa.status, "
                "ap.business_name, lm.pcode AS township_pcode, lm.name_my AS township_name_my, "
                "aa.submitted_experience_years AS experience_years, "
                "ap.bio_my, aa.nrc_or_id_document_url, aa.portfolio_sample_urls, "
                "aa.admin_reviewer_id, aa.admin_decision_notes, "
                "aa.submitted_at, aa.reviewed_at "
                "FROM artist_applications aa "
                "JOIN artist_profiles ap ON ap.id = aa.artist_id "
                "JOIN locations_myanmar lm ON lm.pcode = ap.township_pcode "
                "WHERE 1=1"
            ]
            params: Dict[str, Any] = {}
            if status_filter and isinstance(status_filter, str):
                sql_parts.append("AND aa.status = :status")
                params["status"] = status_filter
            sql_parts.append("ORDER BY aa.submitted_at DESC")

            rows = db.execute(text(" ".join(sql_parts)), params).fetchall()

            # Fetch applicant names and phones from users table
            results = []
            for row in rows:
                user_row = db.execute(
                    text("SELECT full_name, phone_number, email FROM users WHERE id = :id"),
                    {"id": str(row.user_id)},
                ).fetchone()
                results.append(
                    ArtistApplicationResponse(
                        id=str(row.id),
                        artist_id=str(row.artist_id),
                        user_id=str(row.user_id),
                        status=row.status,
                        full_name=user_row.full_name if user_row else "Unknown",
                        phone_number=user_row.phone_number if user_row else "",
                        email=user_row.email if user_row else None,
                        business_name=row.business_name,
                        township_pcode=row.township_pcode,
                        township_name_my=row.township_name_my,
                        experience_years=row.experience_years,
                        bio_my=row.bio_my,
                        nrc_or_id_document_url=row.nrc_or_id_document_url,
                        portfolio_sample_urls=row.portfolio_sample_urls,
                        admin_reviewer_id=str(row.admin_reviewer_id) if row.admin_reviewer_id else None,
                        admin_decision_notes=row.admin_decision_notes,
                        submitted_at=row.submitted_at.isoformat() if hasattr(row.submitted_at, "isoformat") else str(row.submitted_at),
                        reviewed_at=row.reviewed_at.isoformat() if row.reviewed_at and hasattr(row.reviewed_at, "isoformat") else None,
                    )
                )
            return results
        except Exception:
            db.rollback()
            raise

    # ── In-memory fallback ─────────────────────────────────────────────────
    apps = list(APPLICATIONS_STORE.values())
    if status_filter and isinstance(status_filter, str):
        apps = [a for a in apps if a.get("status") == status_filter]
    apps.sort(key=lambda x: x.get("submitted_at", ""), reverse=True)
    return [ArtistApplicationResponse(**a) for a in apps]


@router.post(
    "/admin/applications/{app_id}/action",
    response_model=ArtistApplicationResponse,
    tags=["Admin"],
)
def review_artist_application(
    app_id: str,
    payload: AdminApplicationDecisionRequest,
    current_user: Dict[str, Any] = Depends(require_role(["ADMIN"])),
    db: Optional[Session] = Depends(get_db),
) -> ArtistApplicationResponse:
    """
    Admin action on an artist application:
    - APPROVE: Sets application and artist status to APPROVED.
               Artist immediately becomes visible in public search.
    - REJECT: Rejects with admin notes.
    - REQUEST_MORE_INFO: Sets status to NEEDS_MORE_INFORMATION.
    - SUSPEND: Suspends artist profile, removing from public directory immediately.

    All actions are recorded in audit_logs.
    ADMIN role is verified from the database, never from the JWT.
    """
    # Map action string to new status
    ACTION_STATUS_MAP = {
        "APPROVE": "APPROVED",
        "REJECT": "REJECTED",
        "REQUEST_MORE_INFO": "NEEDS_MORE_INFORMATION",
        "SUSPEND": "SUSPENDED",
    }
    if payload.action not in ACTION_STATUS_MAP:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported action: {payload.action}",
        )
    new_status = ACTION_STATUS_MAP[payload.action]

    db = _resolve_db(db)
    require_db_in_production(db)
    if db:
        try:
            app_row = db.execute(
                text(
                    "SELECT aa.id, aa.artist_id, aa.user_id, aa.status, "
                    "ap.business_name, lm.pcode AS township_pcode, lm.name_my AS township_name_my, "
                    "aa.submitted_experience_years AS experience_years, "
                    "ap.bio_my, aa.nrc_or_id_document_url, aa.portfolio_sample_urls, "
                    "aa.admin_reviewer_id, aa.admin_decision_notes, "
                    "aa.submitted_at, aa.reviewed_at "
                    "FROM artist_applications aa "
                    "JOIN artist_profiles ap ON ap.id = aa.artist_id "
                    "JOIN locations_myanmar lm ON lm.pcode = ap.township_pcode "
                    "WHERE aa.id = :id"
                ),
                {"id": app_id},
            ).fetchone()
            if not app_row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Application '{app_id}' not found.",
                )

            old_status = app_row.status
            artist_id = str(app_row.artist_id)

            # Update application status
            db.execute(
                text(
                    "UPDATE artist_applications "
                    "SET status = :status, admin_reviewer_id = :reviewer, "
                    "admin_decision_notes = :notes, reviewed_at = NOW() "
                    "WHERE id = :id"
                ),
                {
                    "status": new_status,
                    "reviewer": current_user["id"],
                    "notes": payload.admin_notes,
                    "id": app_id,
                },
            )

            # Update artist profile status
            is_verified = payload.action == "APPROVE"
            db.execute(
                text(
                    "UPDATE artist_profiles SET status = :status, is_verified = :verified "
                    "WHERE id = :id"
                ),
                {"status": new_status, "verified": is_verified, "id": artist_id},
            )

            # Audit log
            db.execute(
                text(
                    "INSERT INTO audit_logs "
                    "(id, actor_user_id, action, target_type, target_id, details, created_at) "
                    "VALUES (:id, :actor, :action, 'artist_application', :target, :details, NOW())"
                ),
                {
                    "id": str(uuid.uuid4()),
                    "actor": current_user["id"],
                    "action": f"APPLICATION_{payload.action}",
                    "target": app_id,
                    "details": (
                        f"Status: {old_status} → {new_status}. "
                        f"Notes: {payload.admin_notes or 'None'}"
                    ),
                },
            )
            db.commit()

            # Fetch updated user info
            user_row = db.execute(
                text("SELECT full_name, phone_number, email FROM users WHERE id = :id"),
                {"id": str(app_row.user_id)},
            ).fetchone()

            return ArtistApplicationResponse(
                id=app_id,
                artist_id=artist_id,
                user_id=str(app_row.user_id),
                status=new_status,
                full_name=user_row.full_name if user_row else "Unknown",
                phone_number=user_row.phone_number if user_row else "",
                email=user_row.email if user_row else None,
                business_name=app_row.business_name,
                township_pcode=app_row.township_pcode,
                township_name_my=app_row.township_name_my,
                experience_years=app_row.experience_years,
                bio_my=app_row.bio_my,
                nrc_or_id_document_url=app_row.nrc_or_id_document_url,
                portfolio_sample_urls=app_row.portfolio_sample_urls,
                admin_reviewer_id=current_user["id"],
                admin_decision_notes=payload.admin_notes,
                submitted_at=app_row.submitted_at.isoformat() if hasattr(app_row.submitted_at, "isoformat") else str(app_row.submitted_at),
                reviewed_at=datetime.now(timezone.utc).isoformat(),
            )
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            raise

    # ── In-memory fallback ─────────────────────────────────────────────────
    if app_id not in APPLICATIONS_STORE:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application '{app_id}' not found.",
        )
    application = APPLICATIONS_STORE[app_id]
    old_status = application["status"]
    artist_id = application["artist_id"]

    target_artist = next((a for a in DYNAMIC_ARTISTS if a["id"] == artist_id), None)
    if target_artist:
        target_artist["status"] = new_status
        if payload.action == "APPROVE":
            target_artist["is_verified"] = True

    application["status"] = new_status
    application["admin_reviewer_id"] = current_user["id"]
    application["admin_decision_notes"] = payload.admin_notes
    application["reviewed_at"] = datetime.now(timezone.utc).isoformat()

    AUDIT_LOGS_STORE.append({
        "id": str(uuid.uuid4()),
        "actor_user_id": current_user["id"],
        "action": f"APPLICATION_{payload.action}",
        "target_type": "artist_application",
        "target_id": app_id,
        "details": f"Status: {old_status} → {new_status}. Notes: {payload.admin_notes or 'None'}",
        "created_at": datetime.now(timezone.utc).isoformat(),
    })

    return ArtistApplicationResponse(**application)


@router.get("/admin/audit-logs", response_model=List[AuditLogResponse], tags=["Admin"])
def list_audit_logs(
    target_type: Optional[str] = Query(None),
    current_user: Dict[str, Any] = Depends(require_role(["ADMIN"])),
    db: Optional[Session] = Depends(get_db),
) -> List[AuditLogResponse]:
    """Retrieve system audit logs. Requires ADMIN role."""
    db = _resolve_db(db)
    require_db_in_production(db)
    if db:
        try:
            sql_parts = [
                "SELECT id, actor_user_id, action, target_type, target_id, details, created_at "
                "FROM audit_logs WHERE 1=1"
            ]
            params: Dict[str, Any] = {}
            if target_type and isinstance(target_type, str):
                sql_parts.append("AND target_type = :target_type")
                params["target_type"] = target_type
            sql_parts.append("ORDER BY created_at DESC")

            rows = db.execute(text(" ".join(sql_parts)), params).fetchall()
            return [
                AuditLogResponse(
                    id=str(row.id),
                    actor_user_id=str(row.actor_user_id),
                    action=row.action,
                    target_type=row.target_type,
                    target_id=str(row.target_id),
                    details=row.details,
                    created_at=row.created_at.isoformat() if hasattr(row.created_at, "isoformat") else str(row.created_at),
                )
                for row in rows
            ]
        except Exception:
            db.rollback()
            raise

    # ── In-memory fallback ─────────────────────────────────────────────────
    logs = list(AUDIT_LOGS_STORE)
    if target_type and isinstance(target_type, str):
        logs = [l for l in logs if l.get("target_type") == target_type]
    logs.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    return [AuditLogResponse(**l) for l in logs]
