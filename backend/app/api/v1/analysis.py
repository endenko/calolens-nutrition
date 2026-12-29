"""Food scan analysis, clarification, idempotent confirm, before/after, and OCR endpoints."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, Response, UploadFile, status
from pydantic import BaseModel, Field

from app.core.auth import AuthenticatedUser, get_current_user
from app.core.config import Settings, get_settings
from app.core.errors import AppError
from app.repositories.sqlite_store import SQLiteStore, get_store
from app.schemas.analysis import FoodAnalysisResponse, FoodItemPrediction, MealType
from app.schemas.nutrition import FoodNutritionRecord, NutrientProfile
from app.services.ai_provider import FoodRecognitionProvider, ImagePayload
from app.services.before_after import compare_before_after_meal
from app.services.clarification_engine import (
    RuleBasedClarificationEngine,
    apply_clarification_answers,
)
from app.services.image_quality import inspect_image_quality, preprocess_meal_image
from app.services.nutrition_calculator import calculate_food_macros, calculate_meal_totals
from app.services.nutrition_matcher import enrich_analysis_with_nutrition
from app.services.ocr_parser import parse_nutrition_label_text
from app.services.vlm_providers import get_recognition_provider, inspect_ai_runtime

router = APIRouter(tags=["scans"])


class ClarifyScanRequest(BaseModel):
    answers: dict[str, str] = Field(default_factory=dict)


class ConfirmScanRequest(BaseModel):
    meal_type: MealType = "lunch"
    title: str | None = None
    idempotency_key: str | None = None
    consumed_at: str | None = None
    items_override: list[FoodItemPrediction] | None = None


class BeforeAfterRequest(BaseModel):
    before_items: list[dict[str, Any]]
    after_items: list[dict[str, Any]]


class OCRLabelRequest(BaseModel):
    raw_ocr_text: str = Field(min_length=1)
    consumed_servings: Decimal | None = Field(default=None, ge=0)
    consumed_fraction_of_package: Decimal | None = Field(default=None, ge=0)
    user_verified: bool = False
    verified: dict[str, Any] | None = None


def _stage(stage_name: str, detail: str | None = None) -> dict[str, Any]:
    return {
        "stage": stage_name,
        "timestamp": datetime.now(UTC).isoformat(),
        "detail": detail,
    }


def _resolve_provider(settings: Settings = Depends(get_settings)) -> FoodRecognitionProvider:  # noqa: B008
    return get_recognition_provider(settings)


def _list_all_foods(store: SQLiteStore, user_id: str) -> list[dict[str, Any]]:
    """Fetch every accessible food record without silently truncating at page_size=100."""
    collected: list[dict[str, Any]] = []
    page = 1
    while True:
        chunk, total = store.list_foods(user_id=user_id, page=page, page_size=100)
        collected.extend(chunk)
        if not chunk or len(collected) >= int(total):
            break
        page += 1
    return collected


def _prepare_vlm_payload(
    raw_bytes: bytes,
    *,
    detected_format: str | None,
    width_px: int | None,
    height_px: int | None,
    max_side_px: int,
    angle: str,
) -> tuple[ImagePayload, bool]:
    """Normalize decodable images (EXIF transpose, resize, JPEG q85) before VLM inference."""
    if detected_format in {"jpeg", "png", "webp"}:
        try:
            processed = preprocess_meal_image(raw_bytes, max_side_px=max_side_px, jpeg_quality=85)
            return (
                ImagePayload(
                    content=processed,
                    content_type="image/jpeg",
                    width_px=width_px,
                    height_px=height_px,
                    angle=angle,
                ),
                True,
            )
        except Exception:
            pass
    mime = f"image/{detected_format}" if detected_format else "application/octet-stream"
    return (
        ImagePayload(
            content=raw_bytes,
            content_type=mime,
            width_px=width_px,
            height_px=height_px,
            angle=angle,
        ),
        False,
    )


@router.get("/models/status", summary="Inspect active AI recognition model and runtime status")
async def get_models_status(
    settings: Settings = Depends(get_settings),  # noqa: B008
    provider: FoodRecognitionProvider = Depends(_resolve_provider),  # noqa: B008
) -> dict[str, Any]:
    report = inspect_ai_runtime(settings)
    # Reflect dependency-overridden providers honestly if tests/runtime inject one
    report["active"] = provider.describe_model()
    return report


@router.post(
    "/scans", status_code=status.HTTP_201_CREATED, summary="Submit meal photo(s) for analysis"
)
async def create_scan(
    file: UploadFile = File(...),  # noqa: B008
    secondary_file: UploadFile | None = File(default=None),  # noqa: B008
    scan_mode: str = Form(default="multi_food"),
    meal_type: MealType | None = Form(default=None),  # noqa: B008
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
    settings: Settings = Depends(get_settings),  # noqa: B008
    provider: FoodRecognitionProvider = Depends(_resolve_provider),  # noqa: B008
) -> dict[str, Any]:
    stages: list[dict[str, Any]] = []
    raw_bytes = await file.read()
    quality = inspect_image_quality(raw_bytes, max_upload_mb=settings.max_upload_mb)
    stages.append(_stage("image_quality", f"status={quality.status}"))
    if not quality.is_usable:
        raise AppError(
            code="INVALID_IMAGE",
            message="; ".join(quality.issues) or "Uploaded image failed validation.",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    secondary_quality: dict[str, Any] | None = None
    sec_payload: ImagePayload | None = None
    sec_preprocessed = False
    if secondary_file is not None:
        sec_bytes = await secondary_file.read()
        sec_report = inspect_image_quality(sec_bytes, max_upload_mb=settings.max_upload_mb)
        if not sec_report.is_usable:
            raise AppError(
                code="INVALID_SECONDARY_IMAGE",
                message="; ".join(sec_report.issues) or "Secondary image failed validation.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        sec_payload, sec_preprocessed = _prepare_vlm_payload(
            sec_bytes,
            detected_format=sec_report.detected_format,
            width_px=sec_report.width_px,
            height_px=sec_report.height_px,
            max_side_px=settings.ai_preprocess_max_side_px,
            angle="side_45",
        )
        secondary_quality = {
            "status": sec_report.status,
            "detected_format": sec_report.detected_format,
            "width_px": sec_report.width_px,
            "height_px": sec_report.height_px,
            "mean_brightness": sec_report.mean_brightness,
            "sharpness_score": sec_report.sharpness_score,
            "preprocessed": sec_preprocessed,
            "warnings": sec_report.warnings,
        }

    primary_payload, primary_preprocessed = _prepare_vlm_payload(
        raw_bytes,
        detected_format=quality.detected_format,
        width_px=quality.width_px,
        height_px=quality.height_px,
        max_side_px=settings.ai_preprocess_max_side_px,
        angle="top_down",
    )
    images_to_analyze = [primary_payload]
    if sec_payload is not None:
        images_to_analyze.append(sec_payload)

    analysis = await provider.analyze_images(images_to_analyze, locale="vi-VN", mode=scan_mode)
    stages.append(
        _stage(
            "food_detection",
            (
                f"provider={provider.provider_name}; model={provider.model_version}; "
                f"images={len(images_to_analyze)}; preprocessed={primary_preprocessed}"
            ),
        )
    )
    foods_catalog = _list_all_foods(store, user.user_id)
    enriched = enrich_analysis_with_nutrition(analysis, foods_catalog)
    stages.append(_stage("nutrition_lookup", f"items={len(enriched.food_items)}"))
    questions = RuleBasedClarificationEngine().generate_questions(enriched)
    stages.append(_stage("clarification_generation", f"questions={len(questions)}"))
    enriched = enriched.model_copy(
        update={
            "meal_type": meal_type or enriched.meal_type,
            "clarification_questions": enriched.clarification_questions or questions,
        }
    )
    stages.append(_stage("ready", "needs_confirmation"))

    scan_record = store.save_scan(
        user.user_id,
        {
            "id": enriched.analysis_id or f"scan_{uuid4().hex[:12]}",
            "status": "needs_confirmation",
            "scan_mode": scan_mode,
            "meal_type": enriched.meal_type,
            "image_quality": {
                "status": quality.status,
                "detected_format": quality.detected_format,
                "width_px": quality.width_px,
                "height_px": quality.height_px,
                "mean_brightness": quality.mean_brightness,
                "overexposed_ratio": quality.overexposed_ratio,
                "sharpness_score": quality.sharpness_score,
                "preprocessed": primary_preprocessed,
                "warnings": quality.warnings,
                "has_secondary_angle": secondary_quality is not None,
                "secondary_angle": secondary_quality,
                "ai_provider": provider.provider_name,
                "ai_model_version": provider.model_version,
                "multi_angle_sent": len(images_to_analyze) >= 2 and provider.supports_multi_angle,
            },
            "analysis": enriched.model_dump(mode="json"),
            "stages": stages,
        },
    )
    return scan_record


@router.get("/scans/{scan_id}/stages", summary="Get authentic timestamped scan stage history")
async def get_scan_stages(
    scan_id: str,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    found = store.get_scan(user.user_id, scan_id)
    if not found:
        raise AppError(
            code="SCAN_NOT_FOUND",
            message=f"Scan '{scan_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return {"scan_id": scan_id, "status": found["status"], "stages": found.get("stages", [])}


@router.get("/scans/{scan_id}", summary="Retrieve scan status and prediction result")
async def get_scan(
    scan_id: str,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    found = store.get_scan(user.user_id, scan_id)
    if not found:
        raise AppError(
            code="SCAN_NOT_FOUND",
            message=f"Scan '{scan_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return found


@router.post("/scans/{scan_id}/clarify", summary="Submit answers to AI clarification questions")
async def clarify_scan(
    scan_id: str,
    payload: ClarifyScanRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    found = store.get_scan(user.user_id, scan_id)
    if not found or not found.get("analysis"):
        raise AppError(
            code="SCAN_NOT_FOUND",
            message=f"Scan '{scan_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    analysis = FoodAnalysisResponse(**found["analysis"])
    adjusted = apply_clarification_answers(analysis, payload.answers)
    foods_catalog = _list_all_foods(store, user.user_id)
    recalculated = enrich_analysis_with_nutrition(adjusted, foods_catalog)
    return store.save_scan(
        user.user_id,
        {
            **found,
            "analysis": recalculated.model_dump(mode="json"),
        },
    )


@router.post("/scans/{scan_id}/confirm", summary="Confirm scan and save to meal diary (idempotent)")
async def confirm_scan(
    scan_id: str,
    payload: ConfirmScanRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    found = store.get_scan(user.user_id, scan_id)
    if not found or not found.get("analysis"):
        raise AppError(
            code="SCAN_NOT_FOUND",
            message=f"Scan '{scan_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    if found.get("status") == "confirmed" and found.get("confirmed_meal_id"):
        existing_meal = store.get_meal(user.user_id, found["confirmed_meal_id"])
        return {"scan": found, "meal": existing_meal, "idempotent_replay": True}

    analysis = FoodAnalysisResponse(**found["analysis"])
    active_items = (
        payload.items_override if payload.items_override is not None else analysis.food_items
    )
    foods_catalog = _list_all_foods(store, user.user_id)
    calc_results = []
    meal_items = []
    unmatched_kcal = Decimal("0")
    has_unmatched_kcal = False
    for item in active_items:
        matched = next(
            (
                f
                for f in foods_catalog
                if item.nutrition_source and item.nutrition_source.endswith(f["source_record_id"])
            ),
            None,
        )
        if matched:
            rec = FoodNutritionRecord(
                food_id=matched["food_id"],
                name_vi=matched["name_vi"],
                nutrients_per_100g=NutrientProfile(**matched["nutrients_per_100g"]),
                data_source=matched["data_source"],
                source_record_id=matched["source_record_id"],
                source_version=matched["source_version"],
            )
            res = calculate_food_macros(rec, item.estimated_weight_g, is_estimate=True)
            calc_results.append(res)
            snap = res.nutrients.model_dump()
            src_id, src_ver = rec.source_record_id, rec.source_version
        else:
            if item.calories_kcal is not None:
                unmatched_kcal += item.calories_kcal
                has_unmatched_kcal = True
            snap = {"calories_kcal": item.calories_kcal}
            src_id, src_ver = item.nutrition_source, "unmatched"
        meal_items.append(
            {
                "food_id": matched["food_id"] if matched else None,
                "item_name": item.name,
                "edible_weight_g": item.estimated_weight_g,
                "serving_unit": "g",
                "estimation_method": item.estimation_method,
                "is_estimate": True,
                "snapshot_nutrients": snap,
                "snapshot_source_record_id": src_id,
                "snapshot_source_version": src_ver,
            }
        )

    totals = calculate_meal_totals(calc_results).model_dump() if calc_results else {}
    if has_unmatched_kcal:
        base_kcal = totals.get("calories_kcal")
        totals["calories_kcal"] = (
            base_kcal if base_kcal is not None else Decimal("0")
        ) + unmatched_kcal
    client_id = payload.idempotency_key or f"scan_confirm_{scan_id}"
    meal, _created = store.create_meal(
        user.user_id,
        {
            "client_id": client_id,
            "meal_type": payload.meal_type,
            "title": payload.title or analysis.dish_name,
            "consumed_at": payload.consumed_at,
            "totals": totals,
            "items": meal_items,
        },
    )
    updated_scan = store.save_scan(
        user.user_id,
        {
            **found,
            "status": "confirmed",
            "confirmed_meal_id": meal["id"],
            "idempotency_key": client_id,
            "stages": [*found.get("stages", []), _stage("confirmed", f"meal_id={meal['id']}")],
        },
    )
    store.record_audit_log(
        user_id=user.user_id,
        action="scan_confirm",
        entity_type="food_scan",
        entity_id=scan_id,
        metadata={"meal_id": meal["id"]},
    )
    return {"scan": updated_scan, "meal": meal, "idempotent_replay": False}


@router.post("/scans/{scan_id}/retry", summary="Mark a failed scan ready for retry")
async def retry_scan(
    scan_id: str,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    found = store.get_scan(user.user_id, scan_id)
    if not found:
        raise AppError(
            code="SCAN_NOT_FOUND",
            message=f"Scan '{scan_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return store.save_scan(
        user.user_id,
        {**found, "status": "queued", "error_message": None},
    )


@router.delete("/scans/{scan_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a scan")
async def delete_scan(
    scan_id: str,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> Response:
    if not store.delete_scan(user.user_id, scan_id):
        raise AppError(
            code="SCAN_NOT_FOUND",
            message=f"Scan '{scan_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/scans/before-after", summary="Compare before and after meal portions")
async def before_after_scan(
    payload: BeforeAfterRequest,
    _user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
) -> dict[str, Any]:
    return compare_before_after_meal(payload.before_items, payload.after_items)


@router.post("/ocr/nutrition-label", summary="Parse bilingual nutrition facts label text from OCR")
async def scan_nutrition_label(
    payload: OCRLabelRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    parsed = parse_nutrition_label_text(
        payload.raw_ocr_text,
        consumed_servings=payload.consumed_servings,
        consumed_fraction_of_package=payload.consumed_fraction_of_package,
    )
    saved = store.save_label_scan(
        user.user_id,
        {
            "basis_unit": parsed["basis_unit"],
            "raw_ocr_text": parsed["raw_ocr_text"],
            "raw_parsed": parsed["raw_parsed"],
            "verified": payload.verified,
            "warnings": parsed["warnings"],
            "user_verified": payload.user_verified,
        },
    )
    return {**parsed, "scan_id": saved["id"]}
