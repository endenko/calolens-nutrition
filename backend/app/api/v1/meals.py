"""Meal diary CRUD endpoints storing immutable nutrition snapshots."""

from __future__ import annotations

import math
from decimal import Decimal
from typing import Any

from fastapi import APIRouter, Depends, Query, Response, status
from pydantic import BaseModel, Field

from app.core.auth import AuthenticatedUser, get_current_user
from app.core.errors import AppError
from app.repositories.sqlite_store import SQLiteStore, get_store
from app.schemas.analysis import MealType
from app.schemas.nutrition import NutrientProfile

router = APIRouter(prefix="/meals", tags=["meals"])


class MealItemInput(BaseModel):
    food_id: str | None = None
    item_name: str = Field(min_length=1)
    edible_weight_g: Decimal = Field(ge=0)
    serving_unit: str = "g"
    estimation_method: str = "user_measured"
    is_estimate: bool = False
    snapshot_nutrients: NutrientProfile
    snapshot_source_record_id: str | None = None
    snapshot_source_version: str | None = None


class CreateMealRequest(BaseModel):
    client_id: str | None = None
    meal_type: MealType
    title: str | None = None
    consumed_at: str | None = None
    notes: str | None = None
    items: list[MealItemInput] = Field(default_factory=list)


class UpdateMealRequest(BaseModel):
    meal_type: MealType | None = None
    title: str | None = None
    consumed_at: str | None = None
    notes: str | None = None
    items: list[MealItemInput] | None = None


def _compute_totals_from_items(items: list[MealItemInput]) -> dict[str, Decimal | None]:
    fields = (
        "calories_kcal",
        "protein_g",
        "carbs_g",
        "fat_g",
        "fiber_g",
        "sugar_g",
        "sodium_mg",
    )
    totals: dict[str, Decimal | None] = {}
    for field in fields:
        vals = [getattr(i.snapshot_nutrients, field) for i in items]
        present = [v for v in vals if v is not None]
        totals[field] = sum(present, Decimal("0")) if present else None
    return totals


@router.get("", summary="List confirmed meals with optional pagination")
async def list_meals(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    all_meals = store.list_meals(user.user_id)
    total = len(all_meals)
    start = (page - 1) * page_size
    return {
        "items": all_meals[start : start + page_size],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total_items": total,
            "total_pages": math.ceil(total / page_size) if total else 0,
        },
    }


@router.post("", status_code=status.HTTP_201_CREATED, summary="Create a confirmed meal entry")
async def create_meal(
    payload: CreateMealRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    data = {
        "client_id": payload.client_id,
        "meal_type": payload.meal_type,
        "title": payload.title,
        "consumed_at": payload.consumed_at,
        "notes": payload.notes,
        "totals": _compute_totals_from_items(payload.items),
        "items": [i.model_dump(mode="python") for i in payload.items],
    }
    meal, _created = store.create_meal(user.user_id, data)
    return meal


@router.get("/{meal_id}", summary="Get meal details")
async def get_meal(
    meal_id: str,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    meal = store.get_meal(user.user_id, meal_id)
    if not meal:
        raise AppError(
            code="MEAL_NOT_FOUND",
            message=f"Meal '{meal_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return meal


@router.patch("/{meal_id}", summary="Update a confirmed meal entry")
async def update_meal(
    meal_id: str,
    payload: UpdateMealRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    updates: dict[str, Any] = payload.model_dump(exclude_unset=True, mode="python")
    if payload.items is not None:
        updates["totals"] = _compute_totals_from_items(payload.items)
        updates["items"] = [i.model_dump(mode="python") for i in payload.items]
    updated = store.update_meal(user.user_id, meal_id, updates)
    if not updated:
        raise AppError(
            code="MEAL_NOT_FOUND",
            message=f"Meal '{meal_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return updated


@router.delete("/{meal_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a meal entry")
async def delete_meal(
    meal_id: str,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> Response:
    if not store.delete_meal(user.user_id, meal_id):
        raise AppError(
            code="MEAL_NOT_FOUND",
            message=f"Meal '{meal_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
