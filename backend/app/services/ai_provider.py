"""Provider-agnostic AI interfaces for recognition, portion estimation, and clarification.

No mock or fabricated predictions are implemented in production service seams.
Concrete providers (Gemini, OpenAI, Qwen-VL, YOLO+VLM) plug in during Phases 06-08.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Protocol

from app.schemas.analysis import (
    ClarificationQuestion,
    FoodAnalysisResponse,
    FoodItemPrediction,
    PortionUncertainty,
)


@dataclass(frozen=True)
class ImagePayload:
    """Validated image bytes and metadata submitted for analysis."""

    content: bytes
    content_type: str
    width_px: int | None = None
    height_px: int | None = None
    angle: str = "top_down"


class FoodRecognitionProvider(ABC):
    """Abstract interface for Vision Language Model and hybrid recognition providers."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Stable identifier of the backing provider (e.g., 'gemini', 'openai')."""

    @property
    @abstractmethod
    def model_version(self) -> str:
        """Explicit model identifier stored with every prediction."""

    @abstractmethod
    async def analyze_image(
        self,
        image: ImagePayload,
        *,
        locale: str = "vi-VN",
        mode: str = "multi_food",
    ) -> FoodAnalysisResponse:
        """Analyze a meal photograph and return a schema-validated prediction."""

    async def analyze_images(
        self,
        images: list[ImagePayload],
        *,
        locale: str = "vi-VN",
        mode: str = "multi_food",
    ) -> FoodAnalysisResponse:
        """Analyze one or more views of the same meal (e.g., top-down + side angle).

        Subclasses supporting native multi-image prompts override this method.
        Default implementation keeps backward compatibility by analyzing the primary image.
        """
        if not images:
            raise ValueError("At least one ImagePayload is required.")
        return await self.analyze_image(images[0], locale=locale, mode=mode)

    @property
    def supports_multi_angle(self) -> bool:
        """Whether this provider natively forwards multiple meal angles to the model."""
        return False

    def describe_model(self) -> dict[str, object]:
        """Return non-secret metadata describing the active provider and model."""
        return {
            "provider": self.provider_name,
            "model_version": self.model_version,
            "configured": self.provider_name != "unconfigured",
            "supports_multi_angle": self.supports_multi_angle,
        }


class PortionEstimator(Protocol):
    """Protocol for modular portion estimation strategies (Phases 08)."""

    def estimate_portion(
        self,
        item: FoodItemPrediction,
        *,
        reference_diameter_cm: float | None = None,
    ) -> tuple[float, float, float, PortionUncertainty]:
        """Return (estimated_g, lower_g, upper_g, uncertainty_level)."""
        ...


class ClarificationEngine(Protocol):
    """Protocol for high-impact clarification question generators (Phase 08)."""

    def generate_questions(
        self,
        analysis: FoodAnalysisResponse,
        *,
        max_questions: int = 4,
    ) -> list[ClarificationQuestion]:
        """Generate prioritized clarification questions to reduce uncertainty."""
        ...
