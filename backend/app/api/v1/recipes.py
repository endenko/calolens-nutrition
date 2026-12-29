"""User recipe analyzer CRUD endpoints."""

from __future__ import annotations

import math
from decimal import Decimal
from typing import Any

from fastapi import APIRouter, Depends, Query, Response, status
from pydantic import BaseModel, Field

from app.core.auth import AuthenticatedUser, get_current_user
from app.core.errors import AppError
from app.repositories.sqlite_store import SQLiteStore, get_store
from app.schemas.nutrition import FoodNutritionRecord, NutrientProfile
from app.services.nutrition_calculator import calculate_food_macros, calculate_recipe_nutrition

router = APIRouter(prefix="/recipes", tags=["recipes"])


class RecipeIngredientInput(BaseModel):
    food_id: str | None = None
    ingredient_name: str = Field(min_length=1)
    weight_g: Decimal = Field(ge=0)
    nutrients_per_100g: NutrientProfile | None = None


class RecipeRequest(BaseModel):
    name: str = Field(min_length=1)
    servings: Decimal = Field(default=Decimal("1"), gt=0)
    cooked_yield_g: Decimal | None = Field(default=None, gt=0)
    instructions: str | None = None
    ingredients: list[RecipeIngredientInput] = Field(min_length=1)


def _build_recipe_record(
    payload: RecipeRequest, store: SQLiteStore, user_id: str
) -> dict[str, Any]:
    calc_results = []
    serialized_ingredients = []
    for ing in payload.ingredients:
        food = store.get_food(ing.food_id, user_id=user_id) if ing.food_id else None
        if food:
            record = FoodNutritionRecord(
                food_id=food["food_id"],
                name_vi=food["name_vi"],
                nutrients_per_100g=NutrientProfile(**food["nutrients_per_100g"]),
                data_source=food["data_source"],
                source_record_id=food["source_record_id"],
                source_version=food["source_version"],
            )
        elif ing.nutrients_per_100g is not None:
            record = FoodNutritionRecord(
                food_id=ing.food_id or "custom_ingredient",
                name_vi=ing.ingredient_name,
                nutrients_per_100g=ing.nutrients_per_100g,
                data_source="user_provided",
                source_record_id="recipe_inline",
                source_version="user-v1",
            )
        else:
            raise AppError(
                code="INGREDIENT_NUTRITION_MISSING",
                message=(
                    f"Ingredient '{ing.ingredient_name}' requires food_id or nutrients_per_100g."
                ),
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        res = calculate_food_macros(record, ing.weight_g, is_estimate=False)
        calc_results.append(res)
        serialized_ingredients.append(
            {
                "food_id": record.food_id,
                "ingredient_name": ing.ingredient_name,
                "weight_g": str(ing.weight_g),
                "nutrients": res.nutrients.model_dump(mode="json"),
            }
        )

    computed = calculate_recipe_nutrition(
        calc_results,
        servings=payload.servings,
        cooked_yield_g=payload.cooked_yield_g,
    )
    return {
        "name": payload.name,
        "servings": payload.servings,
        "cooked_yield_g": payload.cooked_yield_g,
        "instructions": payload.instructions,
        "ingredients": serialized_ingredients,
        "total_nutrients": computed["total_nutrients"],
        "per_serving_nutrients": computed["per_serving_nutrients"],
    }


@router.get("", summary="List user recipes with optional pagination")
async def list_recipes(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    all_recipes = store.list_recipes(user.user_id)
    total = len(all_recipes)
    start = (page - 1) * page_size
    return {
        "items": all_recipes[start : start + page_size],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total_items": total,
            "total_pages": math.ceil(total / page_size) if total else 0,
        },
    }


@router.post(
    "", status_code=status.HTTP_201_CREATED, summary="Create a recipe and compute nutrition"
)
async def create_recipe(
    payload: RecipeRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    rec = _build_recipe_record(payload, store, user.user_id)
    return store.save_recipe(user.user_id, rec)


@router.patch("/{recipe_id}", summary="Update a recipe")
async def update_recipe(
    recipe_id: str,
    payload: RecipeRequest,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> dict[str, Any]:
    if not store.get_recipe(user.user_id, recipe_id):
        raise AppError(
            code="RECIPE_NOT_FOUND",
            message=f"Recipe '{recipe_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    rec = _build_recipe_record(payload, store, user.user_id)
    rec["id"] = recipe_id
    return store.save_recipe(user.user_id, rec)


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a recipe")
async def delete_recipe(
    recipe_id: str,
    user: AuthenticatedUser = Depends(get_current_user),  # noqa: B008
    store: SQLiteStore = Depends(get_store),  # noqa: B008
) -> Response:
    if not store.delete_recipe(user.user_id, recipe_id):
        raise AppError(
            code="RECIPE_NOT_FOUND",
            message=f"Recipe '{recipe_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
