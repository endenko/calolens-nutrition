"""Admin dashboard API: overview, food verification, model registry, feedback & audit logs."""

from __future__ import annotations

import hmac
from typing import Any, Literal

from fastapi import APIRouter, Depends, Header, Query, status
from pydantic import BaseModel, Field

from app.core.config import Settings, get_settings
from app.core.errors import AppError
from app.repositories.sqlite_store import SQLiteStore, get_store

router = APIRouter(prefix="/admin", tags=["admin"])


def require_admin(
    x_admin_key: str | None = Header(default=None, alias="X-Admin-Key"),
    settings: Settings = Depends(get_settings),  # noqa: B008
) -> None:
    """Fail-closed admin authorization using constant-time key comparison."""
    expected = settings.admin_api_key
    if not expected and settings.app_env in {"development", "test"}:
        expected = "dev-admin-key"
    if not expected or not x_admin_key or not hmac.compare_digest(x_admin_key, expected):
        raise AppError(
            code="ADMIN_FORBIDDEN",
            message="Valid X-Admin-Key header is required for admin endpoints.",
            status_code=status.HTTP_403_FORBIDDEN,
        )


class VerifyFoodRequest(BaseModel):
    verification_status: Literal["verified", "pending_review", "user_provided"] = "verified"


class ModelVersionRequest(BaseModel):
    model_name: str = Field(min_length=1)
    version: str = Field(min_length=1)
    task_type: str = Field(min_length=1)
    provider: str | None = None
    license: str | None = None
    notes: str | None = None
    is_active: bool = True


@router.get("/overview", summary="Admin operational overview counts")
async def admin_overview(
    _admin: None = Depends(require_admin),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return store.get_admin_overview()


@router.patch("/foods/{food_id}/verify", summary="Update food verification status (audited)")
async def verify_food(
    food_id: str,
    payload: VerifyFoodRequest,
    _admin: None = Depends(require_admin),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    updated = store.verify_food(food_id, payload.verification_status)
    if not updated:
        raise AppError(
            code="FOOD_NOT_FOUND",
            message=f"Food '{food_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    store.record_audit_log(
        user_id=None,
        action="food_verify",
        entity_type="food",
        entity_id=food_id,
        metadata={"verification_status": payload.verification_status},
    )
    return updated


@router.get("/feedback", summary="List user product feedback")
async def admin_list_feedback(
    limit: int = Query(default=50, ge=1, le=200),
    _admin: None = Depends(require_admin),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return {"items": store.list_feedback(limit=limit)}


@router.get("/audit-logs", summary="List system audit logs")
async def admin_list_audit_logs(
    limit: int = Query(default=50, ge=1, le=200),
    _admin: None = Depends(require_admin),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return {"items": store.list_audit_logs(limit=limit)}


@router.get("/model-versions", summary="List registered AI model versions")
async def admin_list_model_versions(
    _admin: None = Depends(require_admin),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return {"items": store.list_model_versions()}


@router.post(
    "/model-versions",
    status_code=status.HTTP_201_CREATED,
    summary="Register an AI model version",
)
async def admin_register_model_version(
    payload: ModelVersionRequest,
    _admin: None = Depends(require_admin),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    saved = store.register_model_version(payload.model_dump())
    store.record_audit_log(
        user_id=None,
        action="model_version_register",
        entity_type="model_version",
        entity_id=saved["id"],
        metadata={"model_name": saved["model_name"], "version": saved["version"]},
    )
    return saved
