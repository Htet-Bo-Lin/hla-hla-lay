"""
Authentication, Token Verification, and Role-Based Access Control (RBAC)

PRODUCTION SECURITY CONTRACT:
  1. All JWTs are verified against SUPABASE_JWT_SECRET using HS256.
  2. Roles are NEVER trusted from JWT payload claims.
     Roles are fetched from the trusted server-side `user_roles` table.
  3. The fallback test-token path is strictly disabled in production.
  4. Artists can only manage their own workspace (tenant isolation).
  5. Only the depicted client may approve or reject photo consent.
  6. Supabase `sub` claim = supabase_auth_id; mapped to our internal user record.

CONFIGURATION REQUIRED (backend/api/.env):
  SUPABASE_JWT_SECRET=<your-supabase-jwt-secret>
  SUPABASE_URL=https://<your-project>.supabase.co
  SUPABASE_SERVICE_ROLE_KEY=<your-service-role-key>
  DATABASE_SYNC_URL=postgresql://user:pass@host:5432/dbname
  ENVIRONMENT=production   (disables test-token fallback)
"""
import uuid
from datetime import datetime, timedelta, timezone
from typing import List, Optional, Dict, Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

# ── Security primitives ───────────────────────────────────────────────────────
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security_bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# ── JWT creation (dev/test only — Supabase issues real tokens in production) ──
def create_access_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Creates a signed JWT using SUPABASE_JWT_SECRET.
    Used in tests to generate valid tokens. In production, Supabase issues tokens.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(hours=24))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SUPABASE_JWT_SECRET, algorithm="HS256")


# ── JWT verification ─────────────────────────────────────────────────────────
def _decode_supabase_jwt(token: str) -> Dict[str, Any]:
    """
    Verify a Supabase-issued JWT against SUPABASE_JWT_SECRET (HS256).
    Raises HTTPException on invalid or expired tokens.
    """
    try:
        payload = jwt.decode(
            token,
            settings.SUPABASE_JWT_SECRET,
            algorithms=["HS256"],
            options={"verify_aud": False},  # Supabase JWTs use 'authenticated' as aud
        )
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        )


def decode_jwt_token(token: str) -> Dict[str, Any]:
    """
    Public entry point for JWT decoding.

    - In production: validates against SUPABASE_JWT_SECRET only. Test tokens are
      rejected immediately.
    - In development/test with DEBUG=True: also accepts `test-token-<user_id>`
      convenience tokens for automated testing. These never reach production.

    SECURITY: roles are NOT extracted from the JWT payload here.
    Role resolution happens in get_current_user() via trusted DB lookup.
    """
    is_production = settings.ENVIRONMENT.lower() == "production"

    if is_production:
        # Hard gate: only real Supabase JWTs accepted.
        return _decode_supabase_jwt(token)

    # Development/test: try real JWT first.
    try:
        return _decode_supabase_jwt(token)
    except HTTPException:
        pass

    # Test-only convenience tokens (never usable in production).
    if settings.DEBUG and token.startswith("test-token-"):
        user_id = token.replace("test-token-", "")
        if user_id in _MOCK_USERS_DB:
            user = _MOCK_USERS_DB[user_id]
            return {
                "sub": user["supabase_auth_id"],
                "_test_internal_id": user["id"],  # Shortcut for test resolution
            }

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication failed. Token is invalid or expired.",
        headers={"WWW-Authenticate": "Bearer"},
    )


# ── Trusted DB-side user & role lookup ───────────────────────────────────────
def _db_lookup_user(supabase_auth_id: str) -> Optional[Dict[str, Any]]:
    """
    Performs a synchronous SQL query against `users` and `user_roles` using the
    shared SQLAlchemy engine pool.
    Roles come EXCLUSIVELY from the database — never from the JWT.
    Raises an exception if the database is unavailable (caller handles fallback in dev).
    """
    from sqlalchemy import text
    from app.db.session import get_engine

    engine = get_engine()
    if engine is None:
        return None
    with engine.connect() as conn:
        row = conn.execute(
            text(
                "SELECT u.id, u.supabase_auth_id, u.full_name, u.email, "
                "u.phone_number, u.is_active, ap.id AS artist_profile_id "
                "FROM users u "
                "LEFT JOIN artist_profiles ap ON ap.user_id = u.id "
                "WHERE u.supabase_auth_id = :sid"
            ),
            {"sid": supabase_auth_id},
        ).fetchone()

        if not row:
            return None

        roles_rows = conn.execute(
            text(
                "SELECT role FROM user_roles "
                "WHERE user_id = :uid AND is_active = TRUE"
            ),
            {"uid": str(row.id)},
        ).fetchall()

        return {
            "id": str(row.id),
            "supabase_auth_id": str(row.supabase_auth_id),
            "full_name": row.full_name,
            "email": row.email,
            "phone_number": row.phone_number,
            # Roles come from the database user_roles table, never from the JWT
            "roles": [r.role for r in roles_rows],
            "artist_profile_id": str(row.artist_profile_id) if row.artist_profile_id else None,
            "is_active": row.is_active,
        }


def _fetch_user_from_db_by_supabase_id(supabase_auth_id: str) -> Optional[Dict[str, Any]]:
    """
    Attempts DB lookup with graceful fallback to in-memory stub in development.
    In production, the fallback is disabled and a DB failure raises an error.
    """
    if settings.ENVIRONMENT.lower() == "production":
        # Production: DB must be reachable. No fallback.
        return _db_lookup_user(supabase_auth_id)

    # Development: attempt DB, fall back to in-memory stub if DB not running.
    try:
        result = _db_lookup_user(supabase_auth_id)
        if result:
            return result
    except Exception:
        pass  # DB not running yet — use in-memory stub

    for user in _MOCK_USERS_DB.values():
        if user.get("supabase_auth_id") == supabase_auth_id:
            return user
    return None


# ── In-memory user stub (development / automated tests only) ─────────────────
# These records mirror what the database would contain after the seed migration.
# Roles are defined server-side in this dict — they are NEVER read from a JWT.
# supabase_auth_id UUIDs map to `test-token-<id>` test shortcuts.
#
# NEVER expose these credentials or use them in production.
_MOCK_USERS_DB: Dict[str, Dict[str, Any]] = {
    "u-client-001": {
        "id": "u-client-001",
        "supabase_auth_id": "00000000-0000-0000-0000-000000000001",
        "full_name": "မစုမြတ်နိုး (Su Myat Noe)",
        "phone_number": "09420001122",
        "email": "client@example.com",
        "roles": ["CLIENT"],           # Server-side trusted — never from JWT
        "artist_profile_id": None,
        "is_active": True,
    },
    "u-artist-001": {
        "id": "u-artist-001",
        "supabase_auth_id": "00000000-0000-0000-0000-000000000002",
        "full_name": "မေသူအောင် (May Thu Aung)",
        "phone_number": "09450011223",
        "email": "artist@example.com",
        "roles": ["ARTIST"],           # Server-side trusted — never from JWT
        "artist_profile_id": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
        "is_active": True,
    },
    "u-admin-001": {
        "id": "u-admin-001",
        "supabase_auth_id": "00000000-0000-0000-0000-000000000003",
        "full_name": "ပလက်ဖောင်း စီမံခန့်ခွဲသူ (Admin)",
        "phone_number": "09790011223",
        "email": "admin@hlahlalay.com",
        "roles": ["ADMIN"],            # Server-side trusted — never from JWT
        "artist_profile_id": None,
        "is_active": True,
    },
}


# ── FastAPI Dependencies ──────────────────────────────────────────────────────
def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_bearer)
) -> Dict[str, Any]:
    """
    FastAPI dependency: authenticates the request and returns the verified user.

    SECURITY CHAIN:
      1. Require a Bearer token.
      2. Verify the JWT signature against SUPABASE_JWT_SECRET.
      3. Extract the `sub` claim (= Supabase Auth UUID).
      4. Fetch user record and roles from the DATABASE (never from the JWT).
      5. Reject suspended accounts.

    ROLES ARE NEVER READ FROM THE JWT PAYLOAD.
    They come exclusively from the `user_roles` database table.
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Provide a valid Bearer token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_jwt_token(credentials.credentials)

    # Supabase JWT `sub` = supabase_auth_id (UUID)
    supabase_auth_id = payload.get("sub")

    # Test-token shortcut: internal ID embedded by decode_jwt_token (dev/test only)
    _test_id = payload.get("_test_internal_id")
    if _test_id and settings.DEBUG and settings.ENVIRONMENT.lower() != "production":
        user = _MOCK_USERS_DB.get(_test_id)
    elif supabase_auth_id:
        user = _fetch_user_from_db_by_supabase_id(supabase_auth_id)
    else:
        user = None

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found. The token may be valid but the account does not exist.",
        )

    if not user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account has been suspended.",
        )

    return user


def get_optional_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_bearer)
) -> Optional[Dict[str, Any]]:
    """
    Optional authentication dependency for endpoints that allow public access
    to approved/public resources while restricting private resources to
    authorized callers.
    """
    if not credentials:
        return None
    return get_current_user(credentials)


def require_role(allowed_roles: List[str]):
    """
    Factory dependency for role-based authorization (RBAC).
    Roles are sourced from the database-fetched user record — NEVER from the JWT.
    """
    def role_checker(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
        user_roles = current_user.get("roles", [])
        if not any(role in user_roles for role in allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. This action requires one of: {allowed_roles}",
            )
        return current_user
    return role_checker


def require_artist_access(artist_id: str, current_user: Dict[str, Any]) -> None:
    """
    Tenant isolation: an artist may only manage their own workspace.
    Admins have global access.
    """
    if "ADMIN" in current_user.get("roles", []):
        return

    owned_id = current_user.get("artist_profile_id")
    if owned_id != artist_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tenant isolation: you do not own this artist workspace.",
        )


def verify_client_consent_identity(client_id: str, current_user: Dict[str, Any]) -> None:
    """
    STRICT PRIVACY GUARD: Only the depicted client may approve, reject, or revoke
    photo consent. Artists must NEVER approve consent on behalf of a client.

    Validation is performed against the server-side resolved user ID — not any
    caller-supplied field.
    """
    if current_user["id"] != client_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                "Security violation: Only the depicted client has the legal authority "
                "to approve or reject photo consent."
            ),
        )
