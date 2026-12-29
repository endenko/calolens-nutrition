"""Shared typed interfaces for CaloLens AI detection, depth, VLM, and portion modules.

Research and inference code MUST remain decoupled from FastAPI application logic.
"""

from dataclasses import dataclass, field
from typing import Literal, Protocol


@dataclass(frozen=True)
class BoundingBox:
    """Normalized or pixel-space bounding box [x1, y1, x2, y2]."""

    x1: float
    y1: float
    x2: float
    y2: float
    normalized: bool = True


@dataclass(frozen=True)
class DetectedFoodInstance:
    """Single detected/segmented food instance (Master Prompt Section 6.2)."""

    instance_id: str
    bounding_box: BoundingBox
    predicted_class: str
    model_version: str
    segmentation_mask_ref: str | None = None
    alternative_classes: tuple[str, ...] = ()
    detection_confidence: float | None = None


@dataclass(frozen=True)
class DepthSummary:
    """Relative or calibrated depth statistics for a segmented region."""

    instance_id: str
    is_metric: bool
    median_depth: float
    min_depth: float
    max_depth: float
    model_version: str
    calibration_method: str | None = None


@dataclass(frozen=True)
class VLMFoodHypothesis:
    """Structured multimodal hypothesis separating visible facts from assumptions."""

    dish_name: str
    visible_ingredients: tuple[str, ...] = ()
    likely_hidden_ingredients: tuple[str, ...] = ()
    unknown_ingredients: tuple[str, ...] = ()
    cooking_method: str | None = None
    alternative_dishes: tuple[str, ...] = ()
    model_version: str = ""


@dataclass(frozen=True)
class PortionEstimate:
    """Estimated edible weight with explicit uncertainty bounds and method."""

    instance_id: str
    estimated_weight_g: float
    lower_weight_g: float
    upper_weight_g: float
    measurement_unit: str
    estimation_method: str
    uncertainty_level: Literal["low", "medium", "high"]
    assumptions: tuple[str, ...] = ()
    requires_clarification: bool = False


@dataclass(frozen=True)
class HybridInferenceResult:
    """Combined output of segmentation, VLM, depth, and portion estimation stages."""

    instances: tuple[DetectedFoodInstance, ...] = ()
    vlm_hypothesis: VLMFoodHypothesis | None = None
    depth_summaries: tuple[DepthSummary, ...] = ()
    portion_estimates: tuple[PortionEstimate, ...] = ()
    metadata: dict[str, str] = field(default_factory=dict)


class SegmentationModel(Protocol):
    """Common interface for YOLO/YOLOE/SAM experimental segmentation backends."""

    model_version: str

    def predict(self, image_path: str) -> list[DetectedFoodInstance]:
        """Run detection and instance segmentation on a single image."""
        ...
