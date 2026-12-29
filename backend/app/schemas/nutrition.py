"""Nutrition data contracts using Decimal arithmetic and preserving None for missing values."""

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

MeasurementUnit = Literal[
    "g",
    "kg",
    "ml",
    "bowl",
    "plate",
    "cup",
    "spoon",
    "piece",
    "slice",
    "package",
]


class NutrientProfile(BaseModel):
    """Per-100g or per-serving nutrition profile.

    Missing nutrient values MUST remain None and never be silently coerced to 0.
    """

    calories_kcal: Decimal | None = Field(default=None, ge=0)
    protein_g: Decimal | None = Field(default=None, ge=0)
    carbs_g: Decimal | None = Field(default=None, ge=0)
    fat_g: Decimal | None = Field(default=None, ge=0)
    fiber_g: Decimal | None = Field(default=None, ge=0)
    sugar_g: Decimal | None = Field(default=None, ge=0)
    sodium_mg: Decimal | None = Field(default=None, ge=0)


class ServingConversion(BaseModel):
    """Documented household-unit to gram conversion factor for a specific food."""

    unit: MeasurementUnit
    grams_per_unit: Decimal = Field(gt=0)
    source: str
    notes: str | None = None


class FoodNutritionRecord(BaseModel):
    """Traceable per-100g food nutrition record."""

    food_id: str
    name_vi: str
    name_en: str | None = None
    preparation_method: str | None = None
    is_cooked: bool = True
    edible_portion_ratio: Decimal = Field(default=Decimal("1"), gt=0, le=1)
    density_g_per_ml: Decimal | None = Field(default=None, gt=0)
    nutrients_per_100g: NutrientProfile
    data_source: str
    source_record_id: str
    source_version: str
    verification_status: Literal["verified", "pending_review", "user_provided"] = "pending_review"


class NutritionCalculationResult(BaseModel):
    """Deterministic result of scaling a FoodNutritionRecord to a given edible weight."""

    food_id: str
    edible_weight_g: Decimal = Field(ge=0)
    nutrients: NutrientProfile
    source_record_id: str
    source_version: str
    is_estimate: bool = True
