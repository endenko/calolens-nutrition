"""Deterministic nutrition calculation and summary endpoints."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Any

from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field

from app.core.auth import AuthenticatedUser, get_current_user
from app.core.errors import AppError
from app.repositories.sqlite_store import SQLiteStore, get_store
from app.schemas.nutrition import (
    FoodNutritionRecord,
    MeasurementUnit,
    NutrientProfile,
    ServingConversion,
)
from app.services.daily_insights import generate_daily_insights
from app.services.nutrition_calculator import (
    calculate_daily_totals,
    calculate_food_macros,
    calculate_meal_totals,
    calculate_weekly_summary,
    convert_serving_to_grams,
    to_local_date_str,
)

router = APIRouter(prefix="/nutrition", tags=["nutrition"])


class CalculateItemRequest(BaseModel):
    food_id: str
    quantity: Decimal = Field(ge=0)
    unit: MeasurementUnit = "g"
    scale_percent: Decimal = Field(default=Decimal("100"), gt=0)


class CalculateMealRequest(BaseModel):
    items: list[CalculateItemRequest] = Field(min_length=1)


def _calculate_items(items: list[CalculateItemRequest], store: SQLiteStore) -> dict[str, Any]:
    results = []
    for req in items:
        food = store.get_food(req.food_id)
        if not food:
            raise AppError(
                code="FOOD_NOT_FOUND",
                message=f"Food '{req.food_id}' was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        conv = None
        if req.unit not in {"g", "kg", "ml"}:
            match = next(
                (su for su in food.get("serving_units", []) if su["unit"] == req.unit),
                None,
            )
            if not match:
                raise AppError(
                    code="SERVING_CONVERSION_MISSING",
                    message=f"No documented conversion for unit '{req.unit}' on '{req.food_id}'.",
                    status_code=status.HTTP_400_BAD_REQUEST,
                )
            conv = ServingConversion(
                unit=match["unit"],
                grams_per_unit=Decimal(str(match["grams_per_unit"])),
                source=match["source"],
            )
        try:
            grams = convert_serving_to_grams(
                req.quantity,
                req.unit,
                density_g_per_ml=food["density_g_per_ml"],
                conversion=conv,
            )
        except ValueError as exc:
            raise AppError(
                code="UNIT_CONVERSION_ERROR",
                message=str(exc),
                status_code=status.HTTP_400_BAD_REQUEST,
            ) from exc

        scaled_g = (grams * req.scale_percent) / Decimal("100")
        record = FoodNutritionRecord(
            food_id=food["food_id"],
            name_vi=food["name_vi"],
            nutrients_per_100g=NutrientProfile(**food["nutrients_per_100g"]),
            data_source=food["data_source"],
            source_record_id=food["source_record_id"],
            source_version=food["source_version"],
            verification_status=food["verification_status"],
        )
        results.append(calculate_food_macros(record, scaled_g, is_estimate=True))

    totals = calculate_meal_totals(results)
    return {
        "items": [r.model_dump(mode="json") for r in results],
        "totals": totals.model_dump(mode="json"),
    }


@router.post("/calculate", summary="Calculate deterministic nutrition for food items")
async def calculate_nutrition(
    payload: CalculateMealRequest,
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return _calculate_items(payload.items, store)


@router.post("/recalculate", summary="Recalculate nutrition after portion adjustments")
async def recalculate_nutrition(
    payload: CalculateMealRequest,
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return _calculate_items(payload.items, store)


@router.get("/daily", summary="Get daily nutrition summary (user timezone aware)")
async def get_daily_nutrition(
    target_date: str = Query(default_factory=lambda: date.today().isoformat(), alias="date"),
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    profile = store.ensure_profile(user.user_id)
    tz_name = profile["timezone"]
    meals = store.list_meals(user.user_id)
    summary = calculate_daily_totals(meals, target_date=target_date, tz_name=tz_name)
    day_water = sum(
        (
            w["amount_ml"]
            for w in store.list_water_logs(user.user_id)
            if to_local_date_str(w.get("logged_at"), tz_name) == target_date
        ),
        Decimal("0"),
    )
    meal_types = [
        m["meal_type"]
        for m in meals
        if to_local_date_str(m.get("consumed_at"), tz_name) == target_date
    ]
    summary["total_water_ml"] = day_water
    summary["insights"] = generate_daily_insights(
        summary, total_water_ml=day_water, meal_types_recorded=meal_types
    )
    return summary


@router.get("/weekly", summary="Get weekly nutrition summary (recorded days only)")
async def get_weekly_nutrition(
    end_date: str = Query(default_factory=lambda: date.today().isoformat()),
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    profile = store.ensure_profile(user.user_id)
    meals = store.list_meals(user.user_id)
    end = date.fromisoformat(end_date)
    days = [(end - timedelta(days=offset)).isoformat() for offset in range(6, -1, -1)]
    entries = [
        calculate_daily_totals(meals, target_date=d, tz_name=profile["timezone"]) for d in days
    ]
    return {"days": entries, "summary": calculate_weekly_summary(entries)}


@router.get("/monthly", summary="Get 30-day nutrition summary (recorded days only)")
async def get_monthly_nutrition(
    end_date: str = Query(default_factory=lambda: date.today().isoformat()),
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    profile = store.ensure_profile(user.user_id)
    meals = store.list_meals(user.user_id)
    end = date.fromisoformat(end_date)
    days = [(end - timedelta(days=offset)).isoformat() for offset in range(29, -1, -1)]
    entries = [
        calculate_daily_totals(meals, target_date=d, tz_name=profile["timezone"]) for d in days
    ]
    return {"days": entries, "summary": calculate_weekly_summary(entries)}
