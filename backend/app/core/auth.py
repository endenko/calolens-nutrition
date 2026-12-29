"""Authentication and user-ownership helpers for CaloLens FastAPI backend.

Supports:
- Bearer JWT tokens verified via Supabase Auth when configured.
- Explicit `X-Test-User-Id` header strictly in `development` / `test` environments
  so local offline tests and demos can verify multi-user isolation without bypasses
  in production.
"""

from dataclasses import dataclass
from uuid import UUID

import httpx
from fastapi import Depends, Header, status

from app.core.config import Settings, get_settings
from app.core.errors import AppError


@dataclass(frozen=True)
class AuthenticatedUser:
    """Resolved authenticated caller identity."""

    user_id: str
    email: str | None = None
    is_guest: bool = False


async def _verify_supabase_token(token: str, settings: Settings) -> AuthenticatedUser:
    if not settings.supabase_url or not settings.supabase_anon_key:
        raise AppError(
            code="AUTH_UNCONFIGURED",
            message="Supabase Auth is not configured on this server.",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    url = f"{settings.supabase_url.rstrip('/')}/auth/v1/user"
    headers = {
        "apikey": settings.supabase_anon_key,
        "Authorization": f"Bearer {token}",
    }
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, headers=headers)
    except httpx.HTTPError as exc:
        raise AppError(
            code="AUTH_PROVIDER_ERROR",
            message="Unable to verify access token with authentication provider.",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        ) from exc

    if resp.status_code != 200:
        raise AppError(
            code="UNAUTHORIZED",
            message="Invalid or expired access token.",
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
    data = resp.json()
    return AuthenticatedUser(
        user_id=str(data["id"]),
        email=data.get("email"),
        is_guest=bool(data.get("is_anonymous", False)),
    )


async def get_current_user(
    authorization: str | None = Header(default=None),
    x_test_user_id: str | None = Header(default=None, alias="X-Test-User-Id"),
    settings: Settings = Depends(get_settings),  # noqa: B008
) -> AuthenticatedUser:
    """Resolve authenticated user or raise structured 401."""
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()
        if not token:
            raise AppError(
                code="UNAUTHORIZED",
                message="Bearer token must not be empty.",
                status_code=status.HTTP_401_UNAUTHORIZED,
            )
        return await _verify_supabase_token(token, settings)

    if x_test_user_id and settings.app_env in {"development", "test"}:
        candidate = x_test_user_id.strip()
        try:
            UUID(candidate)
        except ValueError as exc:
            raise AppError(
                code="INVALID_USER_ID",
                message="X-Test-User-Id must be a valid UUID.",
                status_code=status.HTTP_400_BAD_REQUEST,
            ) from exc
        return AuthenticatedUser(user_id=candidate)

    raise AppError(
        code="UNAUTHORIZED",
        message="Authentication required.",
        status_code=status.HTTP_401_UNAUTHORIZED,
    )
