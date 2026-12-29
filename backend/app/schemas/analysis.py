"""AI food analysis response contracts (aligned with Master Prompt Section 8.2)."""

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, model_validator

AnalysisStatus = Literal[
    "queued",
    "processing",
    "needs_confirmation",
    "confirmed",
    "failed",
]

MealType = Literal["breakfast", "lunch", "dinner", "snack"]
PortionUncertainty = Literal["low", "medium", "high"]
EstimationMethod = Literal[
    "visual_serving_prior",
    "hf_classifier_serving_prior",
    "reference_object",
    "segmentation_area",
    "monocular_depth",
    "multi_angle",
    "user_measured",
    "user_adjusted",
    "nutrition_label_ocr",
    "barcode_lookup",
]


class ClarificationQuestion(BaseModel):
    """High-impact question generated to reduce portion or hidden-ingredient uncertainty."""

    field: str
    question: str
    options: list[str] = Field(min_length=2)
    allow_skip: bool = True


class FoodItemPrediction(BaseModel):
    """Single detected food item within a scan result."""

    id: str
    name: str
    estimated_weight_g: Decimal = Field(ge=0)
    weight_range_g: tuple[Decimal, Decimal] | None = None
    calories_kcal: Decimal | None = Field(default=None, ge=0)
    recognition_confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    portion_uncertainty: PortionUncertainty = "high"
    estimation_method: EstimationMethod = "visual_serving_prior"
    nutrition_source: str | None = None
    model_version: str | None = None
    matched_food_id: str | None = None
    alternative_names: list[str] = Field(default_factory=list)
    user_confirmed: bool = False

    @model_validator(mode="after")
    def validate_weight_range(self) -> "FoodItemPrediction":
        if self.weight_range_g is not None:
            low, high = self.weight_range_g
            if low < 0 or high < low:
                raise ValueError("weight_range_g must satisfy 0 <= low <= high")
            if not (low <= self.estimated_weight_g <= high):
                raise ValueError("estimated_weight_g must fall within weight_range_g")
        return self


class FoodAnalysisResponse(BaseModel):
    """Top-level food analysis payload returned by scan endpoints."""

    analysis_id: str
    status: AnalysisStatus
    meal_type: MealType | None = None
    dish_name: str | None = None
    food_items: list[FoodItemPrediction] = Field(default_factory=list)
    estimated_total_kcal: Decimal | None = Field(default=None, ge=0)
    estimated_range_kcal: tuple[Decimal, Decimal] | None = None
    is_partial_result: bool = False
    clarification_questions: list[ClarificationQuestion] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_calorie_range(self) -> "FoodAnalysisResponse":
        if self.estimated_range_kcal is not None:
            low, high = self.estimated_range_kcal
            if low < 0 or high < low:
                raise ValueError("estimated_range_kcal must satisfy 0 <= low <= high")
        return self
