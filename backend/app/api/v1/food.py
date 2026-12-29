"""Food database, diacritic-insensitive search, custom foods, and barcode lookup."""

from __future__ import annotations

import math
from decimal import Decimal
from typing import Any

from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field

from app.core.auth import AuthenticatedUser, get_current_user
from app.core.config import Settings, get_settings
from app.core.errors import AppError
from app.repositories.sqlite_store import SQLiteStore, get_store
from app.schemas.nutrition import NutrientProfile, ServingConversion
from app.services.barcode_service import validate_barcode
from app.services.external_nutrition import OpenFoodFactsClient, USDAFoodDataClient

router = APIRouter(tags=["foods"])


class CustomFoodRequest(BaseModel):
    name_vi: str = Field(min_length=1)
    name_en: str | None = None
    aliases: list[str] = Field(default_factory=list)
    category: str | None = None
    preparation_method: str | None = None
    is_cooked: bool = True
    is_composite_dish: bool = False
    edible_portion_ratio: Decimal = Field(default=Decimal("1.0"), gt=0, le=1)
    density_g_per_ml: Decimal | None = Field(default=None, gt=0)
    nutrients_per_100g: NutrientProfile
    serving_units: list[ServingConversion] = Field(default_factory=list)


@router.get("/foods", summary="List food catalog records with pagination")
async def list_foods(
    category: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    items, total = store.list_foods(category=category, page=page, page_size=page_size)
    return {
        "items": items,
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total_items": total,
            "total_pages": math.ceil(total / page_size) if total else 0,
        },
    }


@router.get("/foods/categories", summary="List all food categories with item counts")
async def list_food_categories(
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return {"items": store.list_categories()}


@router.get("/foods/search", summary="Search foods (Vietnamese diacritic-insensitive)")
async def search_foods_endpoint(
    q: str = Query(default="", description="Search query (Vietnamese or English)"),
    limit: int = Query(default=20, ge=1, le=50),
    include_external: bool = Query(default=False),
    store: SQLiteStore = Depends(get_store),  # noqa: B008
    settings: Settings = Depends(get_settings),  # noqa: B008
) -> dict[str, Any]:
    items = store.search_foods(q, limit=limit)
    external_source: str | None = None
    if include_external and q.strip() and settings.usda_fdc_api_key:
        usda = USDAFoodDataClient(settings.usda_fdc_api_key)
        try:
            ext_items = await usda.search_foods(q, page_size=min(10, limit))
            if ext_items:
                items = [*items, *ext_items][:limit]
                external_source = "usda_fdc"
        except Exception:
            external_source = "usda_fdc_unavailable"
    return {"query": q, "items": items, "external_source": external_source}


@router.get("/foods/{food_id}", summary="Get food details")
async def get_food(
    food_id: str,
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    found = store.get_food(food_id)
    if not found:
        raise AppError(
            code="FOOD_NOT_FOUND",
            message=f"Food '{food_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return found


@router.get("/foods/{food_id}/nutrition", summary="Get traceable per-100g nutrition record")
async def get_food_nutrition(
    food_id: str,
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    found = store.get_food(food_id)
    if not found:
        raise AppError(
            code="FOOD_NOT_FOUND",
            message=f"Food '{food_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return {
        "food_id": found["food_id"],
        "name_vi": found["name_vi"],
        "nutrients_per_100g": found["nutrients_per_100g"],
        "data_source": found["data_source"],
        "source_record_id": found["source_record_id"],
        "source_version": found["source_version"],
        "verification_status": found["verification_status"],
    }


@router.get("/foods/{food_id}/servings", summary="Get documented serving unit conversions")
async def get_food_servings(
    food_id: str,
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    found = store.get_food(food_id)
    if not found:
        raise AppError(
            code="FOOD_NOT_FOUND",
            message=f"Food '{food_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return {
        "food_id": found["food_id"],
        "density_g_per_ml": found["density_g_per_ml"],
        "serving_units": found["serving_units"],
    }


@router.post(
    "/foods/custom", status_code=status.HTTP_201_CREATED, summary="Create custom user food"
)
async def create_custom_food(
    payload: CustomFoodRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    return store.create_custom_food(user.user_id, payload.model_dump(mode="python"))


@router.get("/barcodes/{barcode}", summary="Lookup packaged product by barcode")
async def lookup_barcode(
    barcode: str,
    store: SQLiteStore = Depends(get_store),  # noqa: B008
    settings: Settings = Depends(get_settings),  # noqa: B008
) -> dict[str, Any]:
    check = validate_barcode(barcode)
    if not check.is_valid:
        raise AppError(
            code="INVALID_BARCODE",
            message=check.reason or "Invalid barcode format.",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    cached = store.get_barcode_product(check.normalized)
    if cached:
        return {"found": True, "source_layer": "local_cache", "product": cached}

    off_client = OpenFoodFactsClient(user_agent=settings.open_food_facts_user_agent)
    try:
        external = await off_client.lookup_barcode(check.normalized)
    except Exception:
        external = None

    if external:
        external["barcode_format"] = check.barcode_format or "UNKNOWN"
        saved = store.save_barcode_product(external)
        return {"found": True, "source_layer": "open_food_facts", "product": saved}

    raise AppError(
        code="BARCODE_NOT_FOUND",
        message="Product not found in local cache or external database.",
        status_code=status.HTTP_404_NOT_FOUND,
        details={
            "barcode": check.normalized,
            "barcode_format": check.barcode_format,
            "fallback_options": "nutrition_label_ocr,manual_entry,create_custom_product",
        },
    )
