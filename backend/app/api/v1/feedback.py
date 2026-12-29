"""User corrections, Personal Food Memory, feedback, and deterministic nutrition assistant."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Any

from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field

from app.core.auth import AuthenticatedUser, get_current_user
from app.repositories.sqlite_store import SQLiteStore, get_store
from app.services.nutrition_assistant import answer_nutrition_question
from app.services.personal_memory import build_personal_suggestions

router = APIRouter(tags=["feedback"])


class CorrectionRequest(BaseModel):
    scan_id: str | None = None
    original_food_name: str | None = None
    corrected_food_name: str = Field(min_length=1)
    original_weight_g: Decimal | None = Field(default=None, ge=0)
    corrected_weight_g: Decimal = Field(ge=0)
    serving_unit: str = "g"
    notes: str | None = None


class FeedbackRequest(BaseModel):
    category: str = Field(min_length=1)
    message: str = Field(min_length=1)
    app_version: str | None = None


class AssistantQueryRequest(BaseModel):
    question: str = Field(min_length=1)
    target_date: str | None = None


@router.post("/corrections", status_code=status.HTTP_201_CREATED, summary="Record user correction")
async def submit_correction(
    payload: CorrectionRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return store.add_correction(user.user_id, payload.model_dump(mode="python"))


@router.get("/memory/suggestions", summary="Get personal food memory suggestions for caller")
async def get_memory_suggestions(
    q: str | None = Query(default=None),
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    if not store.has_consent(user.user_id, "personal_memory"):
        return {
            "consent_granted": False,
            "suggestions": [],
            "note": "Personal food memory is disabled until user grants 'personal_memory' consent.",
        }
    corrections = store.list_corrections(user.user_id)
    return {
        "consent_granted": True,
        "suggestions": build_personal_suggestions(corrections, query=q),
    }


@router.post("/feedback", status_code=status.HTTP_201_CREATED, summary="Submit product feedback")
async def submit_feedback(
    payload: FeedbackRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return store.add_feedback(user.user_id, payload.category, payload.message, payload.app_version)


@router.post(
    "/assistant/query", summary="Ask deterministic nutrition assistant about confirmed meals"
)
async def query_assistant(
    payload: AssistantQueryRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    profile = store.ensure_profile(user.user_id)
    meals = store.list_meals(user.user_id)
    target = payload.target_date or date.today().isoformat()
    end = date.fromisoformat(target)
    week_dates = [(end - timedelta(days=o)).isoformat() for o in range(6, -1, -1)]
    return answer_nutrition_question(
        payload.question,
        meals=meals,
        target_date=target,
        tz_name=profile["timezone"],
        week_dates=week_dates,
    )
