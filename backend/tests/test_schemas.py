"""Schema validation and Decimal nutrition calculation invariant tests."""

from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.analysis import FoodAnalysisResponse, FoodItemPrediction
from app.schemas.nutrition import FoodNutritionRecord, NutrientProfile, ServingConversion
from app.services.nutrition_calculator import (
    calculate_estimation_range,
    calculate_food_calories,
    calculate_food_macros,
    calculate_meal_totals,
    convert_serving_to_grams,
    validate_nutrition_record,
)


def test_food_analysis_response_accepts_section_8_2_example() -> None:
    payload = {
        "analysis_id": "scan_example_001",
        "status": "needs_confirmation",
        "meal_type": "lunch",
        "dish_name": "Cơm tấm sườn trứng",
        "food_items": [
            {
                "id": "food_001",
                "name": "Cơm trắng",
                "estimated_weight_g": Decimal("180"),
                "weight_range_g": (Decimal("150"), Decimal("210")),
                "calories_kcal": Decimal("234"),
                "recognition_confidence": 0.94,
                "portion_uncertainty": "medium",
                "estimation_method": "visual_serving_prior",
                "nutrition_source": "test_fixture",
                "user_confirmed": False,
            }
        ],
        "estimated_total_kcal": Decimal("234"),
        "is_partial_result": True,
        "clarification_questions": [
            {
                "field": "rice_portion",
                "question": "Phần cơm của bạn nhiều hay ít?",
                "options": ["Ít", "Bình thường", "Nhiều", "Không chắc"],
            }
        ],
    }
    parsed = FoodAnalysisResponse(**payload)
    assert parsed.status == "needs_confirmation"
    assert parsed.food_items[0].estimated_weight_g == Decimal("180")


def test_food_item_rejects_weight_outside_range() -> None:
    with pytest.raises(ValidationError):
        FoodItemPrediction(
            id="bad_001",
            name="Cơm trắng",
            estimated_weight_g=Decimal("250"),
            weight_range_g=(Decimal("150"), Decimal("210")),
        )


def test_decimal_calories_and_none_preservation() -> None:
    assert calculate_food_calories(Decimal("180"), Decimal("130")) == Decimal("234.0")
    assert calculate_food_calories(Decimal("180"), None) is None

    record = FoodNutritionRecord(
        food_id="rice_white_cooked",
        name_vi="Cơm trắng",
        nutrients_per_100g=NutrientProfile(
            calories_kcal=Decimal("130"),
            protein_g=Decimal("2.7"),
            carbs_g=Decimal("28.2"),
            fat_g=Decimal("0.3"),
            fiber_g=None,
            sugar_g=None,
            sodium_mg=None,
        ),
        data_source="test_fixture",
        source_record_id="fixture-001",
        source_version="v1",
    )
    assert validate_nutrition_record(record) == []

    scaled = calculate_food_macros(record, Decimal("180"))
    assert scaled.nutrients.calories_kcal == Decimal("234.0")
    assert scaled.nutrients.protein_g == Decimal("4.86")
    # Missing nutrients must remain None, never silently coerced to 0
    assert scaled.nutrients.fiber_g is None
    assert scaled.nutrients.sugar_g is None
    assert scaled.nutrients.sodium_mg is None

    totals = calculate_meal_totals([scaled])
    assert totals.calories_kcal == Decimal("234.0")
    assert totals.fiber_g is None


def test_serving_conversion_requires_density_or_documented_factor() -> None:
    assert convert_serving_to_grams(Decimal("1.5"), "kg") == Decimal("1500.0")
    with pytest.raises(ValueError, match="density_g_per_ml"):
        convert_serving_to_grams(Decimal("20"), "ml")
    assert convert_serving_to_grams(
        Decimal("20"), "ml", density_g_per_ml=Decimal("1.2")
    ) == Decimal("24.0")

    with pytest.raises(ValueError, match="ServingConversion"):
        convert_serving_to_grams(Decimal("1"), "bowl")

    conv = ServingConversion(
        unit="bowl",
        grams_per_unit=Decimal("150"),
        source="documented_test_fixture",
    )
    assert convert_serving_to_grams(Decimal("2"), "bowl", conversion=conv) == Decimal("300")


def test_estimation_range_calculation() -> None:
    assert calculate_estimation_range(Decimal("150"), Decimal("210"), Decimal("130")) == (
        Decimal("195.0"),
        Decimal("273.0"),
    )
    assert calculate_estimation_range(Decimal("150"), Decimal("210"), None) is None
