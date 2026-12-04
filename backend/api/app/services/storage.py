"""
Secure Private Supabase Storage Service for Hla Hla Lay (လှလှလေး)

SECURITY & PRIVACY CONTRACT:
  1. Identifiable client photographs MUST be stored in the private bucket
     (`SUPABASE_STORAGE_BUCKET_PRIVATE_CONSENT`, default: `private-client-photos`).
  2. Direct public bucket URLs must NEVER be issued for client photos.
  3. Access to private photos is mediated strictly through server-authorized
     short-lived signed URLs (default TTL: 300s) after checking:
       - If `is_client_photo` and `consent_status == 'APPROVED'` and `is_public`:
         public/signed display is permitted.
       - Otherwise: ONLY the owning artist, the depicted client, or an ADMIN
         may request a signed URL.
  4. On consent REVOKE or REJECT:
       - Database sets `is_public = FALSE` immediately.
       - `revoke_public_portfolio_copy()` removes any public-bucket copy if one
         was ever created, ensuring zero residual public or cached access.

EXTERNAL CONFIGURATION REQUIRED:
  - SUPABASE_URL=https://<project-ref>.supabase.co
  - SUPABASE_SERVICE_ROLE_KEY=<service-role-key>
  - Create private bucket `private-client-photos` (Public = OFF) in Supabase Dashboard.
  - Create bucket `artist-portfolios` in Supabase Dashboard.
"""
from typing import Optional, Dict, Any
import uuid
import httpx
from fastapi import HTTPException, status

from app.core.config import settings


def require_storage_in_production() -> None:
    """
    Production guard: fail safely with HTTP 503 if Supabase Storage is not
    configured when ENVIRONMENT=production.
    """
    if settings.is_production and not is_storage_configured():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Supabase Storage is not configured for production. "
                "Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY."
            ),
        )


def is_storage_configured() -> bool:
    """Returns True only when real Supabase Storage credentials are configured."""
    return (
        bool(settings.SUPABASE_URL)
        and "placeholder-project" not in settings.SUPABASE_URL
        and "your-project-ref" not in settings.SUPABASE_URL
        and bool(settings.SUPABASE_SERVICE_ROLE_KEY)
        and "placeholder_service_key" not in settings.SUPABASE_SERVICE_ROLE_KEY
        and "your_supabase_service_role_key" not in settings.SUPABASE_SERVICE_ROLE_KEY
    )


def build_private_photo_object_path(artist_id: str, filename: str) -> str:
    """Builds an isolated per-artist object path inside the private bucket."""
    safe_name = filename.replace("\\", "/").split("/")[-1]
    if not safe_name:
        safe_name = f"{uuid.uuid4().hex}.jpg"
    return f"{artist_id}/{uuid.uuid4().hex}_{safe_name}"


def _storage_headers() -> Dict[str, str]:
    return {
        "Authorization": f"Bearer {settings.SUPABASE_SERVICE_ROLE_KEY}",
        "apikey": settings.SUPABASE_SERVICE_ROLE_KEY,
        "Content-Type": "application/json",
    }


def create_signed_upload_url(
    artist_id: str,
    filename: str,
    is_client_photo: bool = True,
) -> Dict[str, Any]:
    """
    Issues a server-authorized signed upload URL for Supabase Storage.
    Client photos are ALWAYS routed to the private bucket.
    """
    bucket = (
        settings.SUPABASE_STORAGE_BUCKET_PRIVATE_CONSENT
        if is_client_photo
        else settings.SUPABASE_STORAGE_BUCKET_PORTFOLIO
    )
    object_path = build_private_photo_object_path(artist_id, filename)

    if not is_storage_configured():
        require_storage_in_production()
        return {
            "storage_configured": False,
            "bucket": bucket,
            "object_path": object_path,
            "signed_upload_url": None,
            "media_url": f"supabase://{bucket}/{object_path}",
            "message": (
                "Supabase Storage is not configured. Set SUPABASE_URL and "
                "SUPABASE_SERVICE_ROLE_KEY in backend/api/.env to enable live uploads."
            ),
        }

    endpoint = f"{settings.SUPABASE_URL.rstrip('/')}/storage/v1/object/upload/sign/{bucket}/{object_path}"
    with httpx.Client(timeout=10.0) as client:
        resp = client.post(endpoint, headers=_storage_headers(), json={})
        resp.raise_for_status()
        data = resp.json()

    signed_path = data.get("url") or ""
    full_signed_url = (
        f"{settings.SUPABASE_URL.rstrip('/')}/storage/v1{signed_path}"
        if signed_path.startswith("/")
        else signed_path
    )
    return {
        "storage_configured": True,
        "bucket": bucket,
        "object_path": object_path,
        "signed_upload_url": full_signed_url,
        "media_url": f"supabase://{bucket}/{object_path}",
    }


def create_signed_read_url(
    media_url: str,
    expires_in_seconds: int = 300,
) -> Dict[str, Any]:
    """
    Generates a short-lived signed read URL for a private Supabase Storage object.
    Callers MUST verify authorization/consent BEFORE invoking this function.
    """
    bucket = settings.SUPABASE_STORAGE_BUCKET_PRIVATE_CONSENT
    object_path = media_url

    if media_url.startswith("supabase://"):
        without_scheme = media_url[len("supabase://"):]
        parts = without_scheme.split("/", 1)
        if len(parts) == 2:
            bucket, object_path = parts[0], parts[1]

    if not is_storage_configured():
        require_storage_in_production()
        return {
            "storage_configured": False,
            "access_url": media_url,
            "expires_in": expires_in_seconds,
        }

    endpoint = f"{settings.SUPABASE_URL.rstrip('/')}/storage/v1/object/sign/{bucket}/{object_path}"
    with httpx.Client(timeout=10.0) as client:
        resp = client.post(
            endpoint,
            headers=_storage_headers(),
            json={"expiresIn": expires_in_seconds},
        )
        resp.raise_for_status()
        data = resp.json()

    signed_path = data.get("signedURL") or data.get("signedUrl") or ""
    full_url = (
        f"{settings.SUPABASE_URL.rstrip('/')}/storage/v1{signed_path}"
        if signed_path.startswith("/")
        else signed_path
    )
    return {
        "storage_configured": True,
        "access_url": full_url,
        "expires_in": expires_in_seconds,
    }


def revoke_public_portfolio_copy(media_url: str) -> bool:
    """
    Immediately removes any public-bucket copy of a photograph when client consent
    is revoked or rejected. Private-bucket objects remain untouched for audit/owner access.
    Returns True if a remote deletion was attempted/succeeded, False if skipped.
    """
    if not is_storage_configured():
        require_storage_in_production()
        return False

    public_bucket = settings.SUPABASE_STORAGE_BUCKET_PORTFOLIO
    prefix = f"supabase://{public_bucket}/"
    if not media_url.startswith(prefix):
        # Object is already isolated in the private bucket; nothing public to delete
        return False

    object_path = media_url[len(prefix):]
    endpoint = f"{settings.SUPABASE_URL.rstrip('/')}/storage/v1/object/{public_bucket}"
    with httpx.Client(timeout=10.0) as client:
        resp = client.request(
            "DELETE",
            endpoint,
            headers=_storage_headers(),
            json={"prefixes": [object_path]},
        )
        return resp.status_code in (200, 204)
