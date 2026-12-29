"""Authentication, profile, guest migration, export, and account deletion endpoints."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel, Field

from app.core.auth import AuthenticatedUser, get_current_user
from app.repositories.sqlite_store import SQLiteStore, get_store

router = APIRouter(tags=["auth"])


class ProfileUpdateRequest(BaseModel):
    display_name: str | None = None
    timezone: str | None = None
    preferred_locale: str | None = None
    age: int | None = Field(default=None, ge=1, le=120)
    height_cm: float | None = Field(default=None, gt=0)
    weight_kg: float | None = Field(default=None, gt=0)
    activity_level: str | None = None
    neutral_diary_mode: bool | None = None
    goals: dict[str, Any] | None = None
    preferences: dict[str, Any] | None = None
    consents: list[dict[str, Any]] | None = None


class GuestMigrationRequest(BaseModel):
    meals: list[dict[str, Any]] = Field(default_factory=list)


@router.get("/auth/me", summary="Get current authenticated user profile")
async def get_current_profile(
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return store.ensure_profile(user.user_id, email=user.email)


@router.patch("/auth/me", summary="Update profile, goals, preferences, or consents")
async def update_current_profile(
    payload: ProfileUpdateRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return store.update_profile(user.user_id, payload.model_dump(exclude_unset=True))


@router.post("/auth/migrate-guest", summary="Idempotently migrate guest local meals to account")
async def migrate_guest_meals(
    payload: GuestMigrationRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    migrated = 0
    skipped_duplicates = 0
    for meal in payload.meals:
        client_id = meal.get("client_id") or meal.get("id")
        if not client_id:
            skipped_duplicates += 1
            continue
        meal_payload = {**meal, "client_id": str(client_id)}
        meal_payload.pop("id", None)
        _saved, created = store.create_meal(user.user_id, meal_payload)
        if created:
            migrated += 1
        else:
            skipped_duplicates += 1
    return {
        "migrated_count": migrated,
        "skipped_duplicates": skipped_duplicates,
    }


@router.get("/account/export", summary="Export all user-owned data as JSON")
async def export_account_data(
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    store.record_audit_log(user_id=user.user_id, action="account_export", entity_type="profile")
    return store.export_user_data(user.user_id)


@router.delete(
    "/account",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user account and cascade all personal records",
)
async def delete_account(
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> Response:
    store.record_audit_log(user_id=None, action="account_delete", entity_type="profile")
    store.delete_account(user.user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
