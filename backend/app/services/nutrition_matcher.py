"""Nutrition matcher & anti-double-counting guard for AI food predictions."""

from __future__ import annotations

from decimal import Decimal
from typing import Any, Literal

from app.schemas.analysis import FoodAnalysisResponse, FoodItemPrediction
from app.schemas.nutrition import FoodNutritionRecord, NutrientProfile
from app.services.nutrition_calculator import calculate_estimation_range, calculate_food_macros
from app.services.vietnamese_search import score_food_match

_INDEPENDENT_ALWAYS_CATEGORIES = frozenset({"drinks", "fruits", "packaged"})
_INDEPENDENT_COMPOSITE_CATEGORIES = frozenset({"drinks", "fruits", "snacks", "packaged"})


def resolve_counting_strategy(
    items: list[FoodItemPrediction],
    foods_catalog: list[dict[str, Any]],
) -> tuple[Literal["composite_dish", "ingredient_breakdown"], list[FoodItemPrediction]]:
    """Prevent double counting between a composite dish and its individual components.

    Rules:
    - Independent accompaniments (drinks, fruits, packaged foods — plus composite snacks
      like 'Chè ba màu') are ALWAYS preserved alongside the main dish and NEVER misclassified
      as ingredients of a main composite dish (e.g., 2 fruits beside 'Hủ tiếu').
    - If both a main-dish composite (e.g., 'Cơm tấm sườn trứng') and >= 2 non-independent
      components are present, prefer the detailed ingredient breakdown; otherwise keep the
      main-dish composite record alone.
    """
    composite_items: list[FoodItemPrediction] = []
    independent_items: list[FoodItemPrediction] = []
    component_items: list[FoodItemPrediction] = []

    for item in items:
        best_match = _find_best_food(item.name, foods_catalog)
        cat = best_match.get("category") if best_match else None
        is_comp = bool(best_match and best_match.get("is_composite_dish"))
        if is_comp:
            if cat in _INDEPENDENT_COMPOSITE_CATEGORIES:
                independent_items.append(item)
            else:
                composite_items.append(item)
        elif cat in _INDEPENDENT_ALWAYS_CATEGORIES:
            independent_items.append(item)
        else:
            component_items.append(item)

    if composite_items and len(component_items) >= 2:
        active_ids = {id(i) for i in component_items} | {id(i) for i in independent_items}
        return "ingredient_breakdown", [i for i in items if id(i) in active_ids]
    if composite_items and component_items:
        active_ids = {id(i) for i in composite_items} | {id(i) for i in independent_items}
        return "composite_dish", [i for i in items if id(i) in active_ids]
    if composite_items:
        active_ids = {id(i) for i in composite_items} | {id(i) for i in independent_items}
        return "composite_dish", [i for i in items if id(i) in active_ids]
    return "ingredient_breakdown", list(items)


def _find_best_food(name: str, foods_catalog: list[dict[str, Any]]) -> dict[str, Any] | None:
    best_key: tuple[int, int] = (0, -1)
    best_food: dict[str, Any] | None = None
    for food in foods_catalog:
        score = score_food_match(name, food)
        if score <= 0:
            continue
        # On exact score tie, prefer non-composite component records over composite dishes.
        tie_rank = 0 if not food.get("is_composite_dish") else -1
        key = (score, tie_rank)
        if key > best_key:
            best_key = key
            best_food = food
    return best_food if best_key[0] >= 50 else None


def _food_to_record(matched: dict[str, Any]) -> FoodNutritionRecord:
    np_raw = matched.get("nutrients_per_100g") or {
        "calories_kcal": matched.get("calories_kcal"),
        "protein_g": matched.get("protein_g"),
        "carbs_g": matched.get("carbs_g"),
        "fat_g": matched.get("fat_g"),
        "fiber_g": matched.get("fiber_g"),
        "sugar_g": matched.get("sugar_g"),
        "sodium_mg": matched.get("sodium_mg"),
    }
    return FoodNutritionRecord(
        food_id=matched["food_id"],
        name_vi=matched["name_vi"],
        name_en=matched.get("name_en"),
        preparation_method=matched.get("preparation_method"),
        is_cooked=bool(matched.get("is_cooked", True)),
        edible_portion_ratio=Decimal(str(matched.get("edible_portion_ratio") or "1")),
        density_g_per_ml=(
            Decimal(str(matched["density_g_per_ml"]))
            if matched.get("density_g_per_ml") is not None
            else None
        ),
        nutrients_per_100g=NutrientProfile(**np_raw),
        data_source=matched["data_source"],
        source_record_id=matched["source_record_id"],
        source_version=matched["source_version"],
        verification_status=matched.get("verification_status", "pending_review"),
    )


def compare_composite_vs_components(
    composite_food_id: str,
    composite_weight_g: Decimal,
    component_specs: list[tuple[str, Decimal]],
    foods_catalog: list[dict[str, Any]],
) -> dict[str, Any]:
    """Deterministically compare a composite dish record against its component breakdown."""
    by_id = {f["food_id"]: f for f in foods_catalog if "food_id" in f}
    if composite_food_id not in by_id:
        raise KeyError(f"Composite food_id not found: {composite_food_id}")

    comp_record = _food_to_record(by_id[composite_food_id])
    comp_calc = calculate_food_macros(comp_record, composite_weight_g, is_estimate=True)
    composite_kcal = comp_calc.nutrients.calories_kcal

    breakdown: list[dict[str, Any]] = []
    components_kcal = Decimal("0")
    missing_kcal = False

    for food_id, weight_g in component_specs:
        if food_id not in by_id:
            raise KeyError(f"Component food_id not found: {food_id}")
        rec = _food_to_record(by_id[food_id])
        calc = calculate_food_macros(rec, weight_g, is_estimate=True)
        n = calc.nutrients
        if n.calories_kcal is None:
            missing_kcal = True
        else:
            components_kcal += n.calories_kcal
        breakdown.append(
            {
                "food_id": rec.food_id,
                "name_vi": rec.name_vi,
                "weight_g": weight_g,
                "calories_kcal": n.calories_kcal,
                "protein_g": n.protein_g,
                "carbs_g": n.carbs_g,
                "fat_g": n.fat_g,
                "fiber_g": n.fiber_g,
                "source_record_id": rec.source_record_id,
            }
        )

    total_comp_kcal: Decimal | None = None if missing_kcal else components_kcal
    delta_kcal: Decimal | None = None
    delta_pct: Decimal | None = None
    if composite_kcal is not None and total_comp_kcal is not None:
        delta_kcal = total_comp_kcal - composite_kcal
        if composite_kcal > 0:
            delta_pct = round((delta_kcal / composite_kcal) * Decimal("100"), 1)

    return {
        "composite_food_id": composite_food_id,
        "composite_name": comp_record.name_vi,
        "composite_weight_g": composite_weight_g,
        "composite_kcal": composite_kcal,
        "components_kcal": total_comp_kcal,
        "delta_kcal": delta_kcal,
        "delta_pct": delta_pct,
        "has_missing_component_kcal": missing_kcal,
        "components": breakdown,
    }


def enrich_analysis_with_nutrition(
    analysis: FoodAnalysisResponse,
    foods_catalog: list[dict[str, Any]],
) -> FoodAnalysisResponse:
    """Match detected items against the nutrition database and compute deterministic calories."""
    _strategy, active_items = resolve_counting_strategy(list(analysis.food_items), foods_catalog)

    enriched_items: list[FoodItemPrediction] = []
    total_kcal = Decimal("0")
    total_low = Decimal("0")
    total_high = Decimal("0")
    has_any_kcal = False
    is_partial = False

    for item in active_items:
        matched = _find_best_food(item.name, foods_catalog)
        if matched is None:
            is_partial = True
            enriched_items.append(
                item.model_copy(
                    update={
                        "calories_kcal": None,
                        "nutrition_source": "unmatched",
                    }
                )
            )
            continue

        record = _food_to_record(matched)
        calc = calculate_food_macros(record, item.estimated_weight_g, is_estimate=True)
        kcal = calc.nutrients.calories_kcal
        if kcal is not None:
            has_any_kcal = True
            total_kcal += kcal
            if item.weight_range_g is not None:
                rng = calculate_estimation_range(
                    item.weight_range_g[0],
                    item.weight_range_g[1],
                    record.nutrients_per_100g.calories_kcal,
                )
                if rng is not None:
                    total_low += rng[0]
                    total_high += rng[1]
            else:
                total_low += kcal
                total_high += kcal
        else:
            is_partial = True

        enriched_items.append(
            item.model_copy(
                update={
                    "calories_kcal": kcal,
                    "nutrition_source": f"{record.data_source}:{record.source_record_id}",
                }
            )
        )

    return analysis.model_copy(
        update={
            "food_items": enriched_items,
            "estimated_total_kcal": total_kcal if has_any_kcal else None,
            "estimated_range_kcal": (total_low, total_high) if has_any_kcal else None,
            "is_partial_result": is_partial or analysis.is_partial_result,
        }
    )
