"""Deterministic Decimal-based nutrition calculation engine.

Rules (Master Prompt Section 8.1):
- Use Decimal arithmetic exclusively.
- Preserve precision internally; round only at explicit output boundaries.
- Never coerce missing nutrient values (None) to zero.
- Never invent nutritional values.
"""

from collections.abc import Sequence
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from app.schemas.nutrition import (
    FoodNutritionRecord,
    MeasurementUnit,
    NutrientProfile,
    NutritionCalculationResult,
    ServingConversion,
)

HUNDRED = Decimal("100")
KCAL_QUANT = Decimal("0.1")
MACRO_QUANT = Decimal("0.01")


def _quantize_optional(value: Decimal | None, quantum: Decimal) -> Decimal | None:
    if value is None:
        return None
    return value.quantize(quantum, rounding=ROUND_HALF_UP)


def _scale_nutrient(per_100g: Decimal | None, weight_g: Decimal) -> Decimal | None:
    if per_100g is None:
        return None
    return (weight_g / HUNDRED) * per_100g


def _sum_optional(values: Sequence[Decimal | None]) -> Decimal | None:
    """Sum non-None Decimal values; return None if every value is missing."""
    present = [v for v in values if v is not None]
    if not present:
        return None
    total = Decimal("0")
    for v in present:
        total += v
    return total


def validate_nutrition_record(record: FoodNutritionRecord) -> list[str]:
    """Validate traceability and basic physical invariants of a nutrition record."""
    issues: list[str] = []
    if not record.food_id.strip():
        issues.append("food_id must not be empty")
    if not record.data_source.strip():
        issues.append("data_source must not be empty")
    if not record.source_record_id.strip():
        issues.append("source_record_id must not be empty")
    if record.edible_portion_ratio <= 0 or record.edible_portion_ratio > 1:
        issues.append("edible_portion_ratio must be in (0, 1]")
    return issues


def audit_atwater_consistency(
    record: FoodNutritionRecord,
    *,
    abs_tolerance_kcal: Decimal = Decimal("15"),
    rel_tolerance_pct: Decimal = Decimal("12"),
) -> dict[str, Any]:
    """Compare stated calories_kcal against Atwater estimate (4*P + 4*C + 9*F).

    Does NOT alter the record; surfaces honest discrepancies (e.g., high-fiber foods
    like roasted peanuts or rounding differences) for nutritionist review.
    """
    p = record.nutrients_per_100g
    if (
        p.calories_kcal is None
        or p.protein_g is None
        or p.carbs_g is None
        or p.fat_g is None
    ):
        return {
            "food_id": record.food_id,
            "status": "incomplete_macros",
            "stated_kcal": p.calories_kcal,
            "atwater_kcal": None,
            "delta_kcal": None,
            "delta_pct": None,
        }
    atwater = _quantize_optional(
        Decimal("4") * p.protein_g + Decimal("4") * p.carbs_g + Decimal("9") * p.fat_g,
        KCAL_QUANT,
    )
    assert atwater is not None
    delta = _quantize_optional(p.calories_kcal - atwater, KCAL_QUANT)
    assert delta is not None
    delta_pct = (
        _quantize_optional((abs(delta) / p.calories_kcal) * HUNDRED, KCAL_QUANT)
        if p.calories_kcal > 0
        else Decimal("0.0")
    )
    assert delta_pct is not None
    within = abs(delta) <= abs_tolerance_kcal or delta_pct <= rel_tolerance_pct
    return {
        "food_id": record.food_id,
        "status": "ok" if within else "review",
        "stated_kcal": p.calories_kcal,
        "atwater_kcal": atwater,
        "delta_kcal": delta,
        "delta_pct": delta_pct,
    }


def convert_serving_to_grams(
    quantity: Decimal,
    unit: MeasurementUnit,
    *,
    density_g_per_ml: Decimal | None = None,
    conversion: ServingConversion | None = None,
) -> Decimal:
    """Convert a quantity in a documented unit to grams.

    Never assumes default bowl/plate weights or water density for arbitrary foods.
    """
    if quantity < 0:
        raise ValueError("quantity must be non-negative")
    if unit == "g":
        return quantity
    if unit == "kg":
        return quantity * Decimal("1000")
    if unit == "ml":
        if density_g_per_ml is None:
            raise ValueError("density_g_per_ml is required to convert ml to grams")
        return quantity * density_g_per_ml
    if conversion is None or conversion.unit != unit:
        raise ValueError(f"Documented ServingConversion is required for unit '{unit}'")
    return quantity * conversion.grams_per_unit


def calculate_food_calories(
    weight_g: Decimal,
    kcal_per_100g: Decimal | None,
) -> Decimal | None:
    """Calculate calories from edible weight in grams and kcal per 100g."""
    if weight_g < 0:
        raise ValueError("weight_g must be non-negative")
    if kcal_per_100g is not None and kcal_per_100g < 0:
        raise ValueError("kcal_per_100g must be non-negative")
    return _quantize_optional(_scale_nutrient(kcal_per_100g, weight_g), KCAL_QUANT)


def calculate_food_macros(
    record: FoodNutritionRecord,
    edible_weight_g: Decimal,
    *,
    is_estimate: bool = True,
) -> NutritionCalculationResult:
    """Scale a traceable FoodNutritionRecord to a given edible weight."""
    if edible_weight_g < 0:
        raise ValueError("edible_weight_g must be non-negative")
    p = record.nutrients_per_100g
    nutrients = NutrientProfile(
        calories_kcal=_quantize_optional(
            _scale_nutrient(p.calories_kcal, edible_weight_g), KCAL_QUANT
        ),
        protein_g=_quantize_optional(_scale_nutrient(p.protein_g, edible_weight_g), MACRO_QUANT),
        carbs_g=_quantize_optional(_scale_nutrient(p.carbs_g, edible_weight_g), MACRO_QUANT),
        fat_g=_quantize_optional(_scale_nutrient(p.fat_g, edible_weight_g), MACRO_QUANT),
        fiber_g=_quantize_optional(_scale_nutrient(p.fiber_g, edible_weight_g), MACRO_QUANT),
        sugar_g=_quantize_optional(_scale_nutrient(p.sugar_g, edible_weight_g), MACRO_QUANT),
        sodium_mg=_quantize_optional(_scale_nutrient(p.sodium_mg, edible_weight_g), MACRO_QUANT),
    )
    return NutritionCalculationResult(
        food_id=record.food_id,
        edible_weight_g=edible_weight_g,
        nutrients=nutrients,
        source_record_id=record.source_record_id,
        source_version=record.source_version,
        is_estimate=is_estimate,
    )


def calculate_meal_totals(items: Sequence[NutritionCalculationResult]) -> NutrientProfile:
    """Sum nutrient profiles across meal items while preserving all-missing fields as None."""
    return NutrientProfile(
        calories_kcal=_quantize_optional(
            _sum_optional([i.nutrients.calories_kcal for i in items]), KCAL_QUANT
        ),
        protein_g=_quantize_optional(
            _sum_optional([i.nutrients.protein_g for i in items]), MACRO_QUANT
        ),
        carbs_g=_quantize_optional(
            _sum_optional([i.nutrients.carbs_g for i in items]), MACRO_QUANT
        ),
        fat_g=_quantize_optional(_sum_optional([i.nutrients.fat_g for i in items]), MACRO_QUANT),
        fiber_g=_quantize_optional(
            _sum_optional([i.nutrients.fiber_g for i in items]), MACRO_QUANT
        ),
        sugar_g=_quantize_optional(
            _sum_optional([i.nutrients.sugar_g for i in items]), MACRO_QUANT
        ),
        sodium_mg=_quantize_optional(
            _sum_optional([i.nutrients.sodium_mg for i in items]), MACRO_QUANT
        ),
    )


def calculate_estimation_range(
    lower_weight_g: Decimal,
    upper_weight_g: Decimal,
    kcal_per_100g: Decimal | None,
) -> tuple[Decimal, Decimal] | None:
    """Compute plausible (min_kcal, max_kcal) range for an uncertain portion weight.

    Note: This is a deterministic weight-bounds range, NOT a statistical confidence interval.
    """
    if lower_weight_g < 0 or upper_weight_g < lower_weight_g:
        raise ValueError("weight bounds must satisfy 0 <= lower_weight_g <= upper_weight_g")
    if kcal_per_100g is None:
        return None
    low = calculate_food_calories(lower_weight_g, kcal_per_100g)
    high = calculate_food_calories(upper_weight_g, kcal_per_100g)
    assert low is not None and high is not None
    return (low, high)


def to_local_date_str(
    raw_ts: str | None,
    tz_name: str = "Asia/Ho_Chi_Minh",
) -> str | None:
    """Convert an ISO-8601 timestamp string to YYYY-MM-DD in the user's local timezone."""
    from datetime import datetime
    from zoneinfo import ZoneInfo

    if not raw_ts:
        return None
    tz = ZoneInfo(tz_name)
    dt = datetime.fromisoformat(str(raw_ts).replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=tz)
    return dt.astimezone(tz).date().isoformat()


def calculate_daily_totals(
    meals: Sequence[dict[str, Any]],
    *,
    target_date: str,
    tz_name: str = "Asia/Ho_Chi_Minh",
) -> dict[str, Any]:
    """Aggregate confirmed meals matching target_date (YYYY-MM-DD) in the user's timezone."""
    matched = [
        meal for meal in meals if to_local_date_str(meal.get("consumed_at"), tz_name) == target_date
    ]

    def _opt(val: Any) -> Decimal | None:
        return None if val is None else Decimal(str(val))

    if not matched:
        return {
            "date": target_date,
            "timezone": tz_name,
            "meal_count": 0,
            "has_records": False,
            "totals": NutrientProfile().model_dump(),
        }

    totals = NutrientProfile(
        calories_kcal=_quantize_optional(
            _sum_optional([_opt(m.get("totals", {}).get("calories_kcal")) for m in matched]),
            KCAL_QUANT,
        ),
        protein_g=_quantize_optional(
            _sum_optional([_opt(m.get("totals", {}).get("protein_g")) for m in matched]),
            MACRO_QUANT,
        ),
        carbs_g=_quantize_optional(
            _sum_optional([_opt(m.get("totals", {}).get("carbs_g")) for m in matched]),
            MACRO_QUANT,
        ),
        fat_g=_quantize_optional(
            _sum_optional([_opt(m.get("totals", {}).get("fat_g")) for m in matched]),
            MACRO_QUANT,
        ),
        fiber_g=_quantize_optional(
            _sum_optional([_opt(m.get("totals", {}).get("fiber_g")) for m in matched]),
            MACRO_QUANT,
        ),
        sugar_g=_quantize_optional(
            _sum_optional([_opt(m.get("totals", {}).get("sugar_g")) for m in matched]),
            MACRO_QUANT,
        ),
        sodium_mg=_quantize_optional(
            _sum_optional([_opt(m.get("totals", {}).get("sodium_mg")) for m in matched]),
            MACRO_QUANT,
        ),
    )
    return {
        "date": target_date,
        "timezone": tz_name,
        "meal_count": len(matched),
        "has_records": True,
        "totals": totals.model_dump(),
    }


def calculate_weekly_summary(daily_entries: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Compute averages strictly over RECORDED days only.

    Unrecorded/missing diary days MUST NOT be treated as 0 kcal.
    """
    recorded = [d for d in daily_entries if d.get("has_records")]
    unrecorded_days = len(daily_entries) - len(recorded)
    if not recorded:
        return {
            "total_days": len(daily_entries),
            "recorded_days": 0,
            "unrecorded_days": unrecorded_days,
            "average_calories_kcal": None,
            "average_protein_g": None,
            "average_carbs_g": None,
            "average_fat_g": None,
            "average_fiber_g": None,
        }

    def _avg_field(field: str, quant: Decimal) -> Decimal | None:
        vals = [
            Decimal(str(d["totals"][field]))
            for d in recorded
            if d.get("totals", {}).get(field) is not None
        ]
        if not vals:
            return None
        total = Decimal("0")
        for v in vals:
            total += v
        return _quantize_optional(total / Decimal(len(vals)), quant)

    return {
        "total_days": len(daily_entries),
        "recorded_days": len(recorded),
        "unrecorded_days": unrecorded_days,
        "average_calories_kcal": _avg_field("calories_kcal", KCAL_QUANT),
        "average_protein_g": _avg_field("protein_g", MACRO_QUANT),
        "average_carbs_g": _avg_field("carbs_g", MACRO_QUANT),
        "average_fat_g": _avg_field("fat_g", MACRO_QUANT),
        "average_fiber_g": _avg_field("fiber_g", MACRO_QUANT),
    }


def calculate_consumed_portion(
    initial_weight_g: Decimal,
    remaining_weight_g: Decimal = Decimal("0"),
    *,
    non_edible_leftover_g: Decimal = Decimal("0"),
    consumed_ratio: Decimal | None = None,
) -> Decimal:
    """Compute edible consumed weight in grams (e.g., before/after meal comparison)."""
    if initial_weight_g < 0 or remaining_weight_g < 0 or non_edible_leftover_g < 0:
        raise ValueError("weights must be non-negative")
    if consumed_ratio is not None:
        if consumed_ratio < 0 or consumed_ratio > 1:
            raise ValueError("consumed_ratio must be in [0, 1]")
        return _quantize_optional(initial_weight_g * consumed_ratio, MACRO_QUANT) or Decimal("0")
    edible_remaining = max(Decimal("0"), remaining_weight_g - non_edible_leftover_g)
    consumed = max(Decimal("0"), initial_weight_g - edible_remaining)
    return _quantize_optional(consumed, MACRO_QUANT) or Decimal("0")


def calculate_recipe_nutrition(
    ingredients: Sequence[NutritionCalculationResult],
    *,
    servings: Decimal,
    cooked_yield_g: Decimal | None = None,
) -> dict[str, Any]:
    """Compute total, per-serving, and optional per-100g-cooked nutrition for a recipe."""
    if servings <= 0:
        raise ValueError("servings must be greater than 0")
    if cooked_yield_g is not None and cooked_yield_g <= 0:
        raise ValueError("cooked_yield_g must be greater than 0")

    total = calculate_meal_totals(ingredients)

    def _div(val: Decimal | None, divisor: Decimal, quant: Decimal) -> Decimal | None:
        if val is None:
            return None
        return _quantize_optional(val / divisor, quant)

    per_serving = NutrientProfile(
        calories_kcal=_div(total.calories_kcal, servings, KCAL_QUANT),
        protein_g=_div(total.protein_g, servings, MACRO_QUANT),
        carbs_g=_div(total.carbs_g, servings, MACRO_QUANT),
        fat_g=_div(total.fat_g, servings, MACRO_QUANT),
        fiber_g=_div(total.fiber_g, servings, MACRO_QUANT),
        sugar_g=_div(total.sugar_g, servings, MACRO_QUANT),
        sodium_mg=_div(total.sodium_mg, servings, MACRO_QUANT),
    )

    per_100g_cooked: dict[str, Decimal | None] | None = None
    if cooked_yield_g is not None:
        factor = cooked_yield_g / HUNDRED
        per_100g_cooked = NutrientProfile(
            calories_kcal=_div(total.calories_kcal, factor, KCAL_QUANT),
            protein_g=_div(total.protein_g, factor, MACRO_QUANT),
            carbs_g=_div(total.carbs_g, factor, MACRO_QUANT),
            fat_g=_div(total.fat_g, factor, MACRO_QUANT),
            fiber_g=_div(total.fiber_g, factor, MACRO_QUANT),
            sugar_g=_div(total.sugar_g, factor, MACRO_QUANT),
            sodium_mg=_div(total.sodium_mg, factor, MACRO_QUANT),
        ).model_dump()

    return {
        "servings": servings,
        "cooked_yield_g": cooked_yield_g,
        "total_nutrients": total.model_dump(),
        "per_serving_nutrients": per_serving.model_dump(),
        "per_100g_cooked": per_100g_cooked,
    }
