"""Analytics, water tracking, weight tracking, and favorite foods endpoints."""

from __future__ import annotations

import calendar
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal
from typing import Any, Literal

from fastapi import APIRouter, Depends, Query, Response, status
from pydantic import BaseModel, Field

from app.core.auth import AuthenticatedUser, get_current_user
from app.core.errors import AppError
from app.repositories.sqlite_store import SQLiteStore, get_store
from app.services.daily_insights import generate_daily_insights
from app.services.nutrition_calculator import (
    calculate_daily_totals,
    calculate_weekly_summary,
    to_local_date_str,
)

router = APIRouter(tags=["statistics"])

StatsPreset = Literal[
    "today",
    "yesterday",
    "last_7_days",
    "last_30_days",
    "current_month",
    "previous_month",
    "custom",
]


class WaterLogRequest(BaseModel):
    amount_ml: Decimal = Field(gt=0)
    logged_at: str | None = None


class WeightLogRequest(BaseModel):
    weight_kg: Decimal = Field(gt=0)
    logged_at: str | None = None
    notes: str | None = None


class FavoriteRequest(BaseModel):
    food_id: str = Field(min_length=1)
    default_weight_g: Decimal | None = Field(default=None, gt=0)


def _resolve_date_window(
    *,
    preset: StatsPreset | None,
    range_days: int,
    start_date: str | None,
    end_date: str,
) -> tuple[date, date]:
    end = date.fromisoformat(end_date)
    if start_date:
        start = date.fromisoformat(start_date)
        return (start, end) if start <= end else (end, start)
    if preset == "today":
        return end, end
    if preset == "yesterday":
        y = end - timedelta(days=1)
        return y, y
    if preset == "last_7_days":
        return end - timedelta(days=6), end
    if preset == "last_30_days":
        return end - timedelta(days=29), end
    if preset == "current_month":
        return end.replace(day=1), end
    if preset == "previous_month":
        prev_end = end.replace(day=1) - timedelta(days=1)
        last_day = calendar.monthrange(prev_end.year, prev_end.month)[1]
        return prev_end.replace(day=1), prev_end.replace(day=last_day)
    return end - timedelta(days=range_days - 1), end


def _macro_distribution_pct(summary: dict[str, Any]) -> dict[str, Decimal] | None:
    p = summary.get("average_protein_g")
    c = summary.get("average_carbs_g")
    f = summary.get("average_fat_g")
    if p is None and c is None and f is None:
        return None
    p_kcal = (Decimal(str(p)) * 4) if p is not None else Decimal("0")
    c_kcal = (Decimal(str(c)) * 4) if c is not None else Decimal("0")
    f_kcal = (Decimal(str(f)) * 9) if f is not None else Decimal("0")
    total = p_kcal + c_kcal + f_kcal
    if total <= 0:
        return None
    return {
        "protein_pct": (p_kcal * 100 / total).quantize(Decimal("0.1")),
        "carbs_pct": (c_kcal * 100 / total).quantize(Decimal("0.1")),
        "fat_pct": (f_kcal * 100 / total).quantize(Decimal("0.1")),
    }


@router.get("/statistics/summary", summary="Get timezone-aware nutrition statistics")
async def get_statistics_summary(
    range_days: int = Query(default=7, ge=1, le=365),
    preset: StatsPreset | None = Query(default=None),  # noqa: B008
    start_date: str | None = Query(default=None),
    end_date: str = Query(default_factory=lambda: date.today().isoformat()),
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    profile = store.ensure_profile(user.user_id)
    tz_name = profile["timezone"]
    meals = store.list_meals(user.user_id)
    win_start, win_end = _resolve_date_window(
        preset=preset,
        range_days=range_days,
        start_date=start_date,
        end_date=end_date,
    )
    span_days = (win_end - win_start).days + 1
    days = [(win_start + timedelta(days=o)).isoformat() for o in range(span_days)]
    day_set = set(days)
    entries = [calculate_daily_totals(meals, target_date=d, tz_name=tz_name) for d in days]
    summary = calculate_weekly_summary(entries)

    prev_end = win_start - timedelta(days=1)
    prev_days = [(prev_end - timedelta(days=o)).isoformat() for o in range(span_days - 1, -1, -1)]
    prev_entries = [
        calculate_daily_totals(meals, target_date=d, tz_name=tz_name) for d in prev_days
    ]
    prev_summary = calculate_weekly_summary(prev_entries)

    period_meals = [m for m in meals if to_local_date_str(m.get("consumed_at"), tz_name) in day_set]
    meal_dist = Counter(m["meal_type"] for m in period_meals)
    food_counts = Counter(i["item_name"] for m in period_meals for i in m.get("items", []))
    water_logs = [
        w
        for w in store.list_water_logs(user.user_id)
        if to_local_date_str(w.get("logged_at"), tz_name) in day_set
    ]
    total_water_ml = sum((w["amount_ml"] for w in water_logs), Decimal("0"))
    corrections = store.list_corrections(user.user_id)
    latest_day = entries[-1] if entries else {"has_records": False, "meal_count": 0, "totals": {}}
    latest_water = sum(
        (
            w["amount_ml"]
            for w in water_logs
            if to_local_date_str(w.get("logged_at"), tz_name) == win_end.isoformat()
        ),
        Decimal("0"),
    )
    latest_types = [
        m["meal_type"]
        for m in period_meals
        if to_local_date_str(m.get("consumed_at"), tz_name) == win_end.isoformat()
    ]

    return {
        "preset": preset or "custom",
        "start_date": win_start.isoformat(),
        "end_date": win_end.isoformat(),
        "range_days": span_days,
        "timezone": tz_name,
        "summary": summary,
        "previous_period_summary": prev_summary,
        "macro_distribution_pct": _macro_distribution_pct(summary),
        "daily_trends": entries,
        "meal_type_distribution": dict(meal_dist),
        "top_foods": [{"name": n, "count": c} for n, c in food_counts.most_common(10)],
        "total_water_ml": total_water_ml,
        "correction_count": len(corrections),
        "insights": generate_daily_insights(
            latest_day, total_water_ml=latest_water, meal_types_recorded=latest_types
        ),
    }


@router.get("/water-logs", summary="List water intake logs")
async def list_water_logs(
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return {"items": store.list_water_logs(user.user_id)}


@router.post("/water-logs", status_code=status.HTTP_201_CREATED, summary="Log water intake")
async def add_water_log(
    payload: WaterLogRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return store.add_water_log(user.user_id, payload.amount_ml, payload.logged_at)


@router.delete(
    "/water-logs/{log_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a water log entry",
)
async def delete_water_log(
    log_id: str,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> Response:
    if not store.delete_water_log(user.user_id, log_id):
        raise AppError(
            code="WATER_LOG_NOT_FOUND",
            message=f"Water log '{log_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/weight-logs", summary="List optional weight logs")
async def list_weight_logs(
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return {"items": store.list_weight_logs(user.user_id)}


@router.post(
    "/weight-logs", status_code=status.HTTP_201_CREATED, summary="Log optional body weight"
)
async def add_weight_log(
    payload: WeightLogRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return store.add_weight_log(user.user_id, payload.weight_kg, payload.logged_at, payload.notes)


@router.delete(
    "/weight-logs/{log_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a weight log entry",
)
async def delete_weight_log(
    log_id: str,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> Response:
    if not store.delete_weight_log(user.user_id, log_id):
        raise AppError(
            code="WEIGHT_LOG_NOT_FOUND",
            message=f"Weight log '{log_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/favorites", summary="List favorite foods")
async def list_favorites(
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return {"items": store.list_favorites(user.user_id)}


@router.post("/favorites", status_code=status.HTTP_201_CREATED, summary="Save favorite food")
async def add_favorite(
    payload: FavoriteRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return store.add_favorite(user.user_id, payload.food_id, payload.default_weight_g)


@router.delete(
    "/favorites/{food_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove a favorite food",
)
async def delete_favorite(
    food_id: str,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> Response:
    if not store.delete_favorite(user.user_id, food_id):
        raise AppError(
            code="FAVORITE_NOT_FOUND",
            message=f"Favorite food '{food_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
