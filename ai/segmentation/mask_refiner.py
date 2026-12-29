"""SAM mask refinement interface stub (Experiment E6: YOLO + SAM)."""

from __future__ import annotations

from dataclasses import replace

from ai.inference.interfaces import DetectedFoodInstance


class SAMMaskRefiner:
    """Refines coarse bounding-box or polygon masks using a SAM-family checkpoint."""

    def __init__(self, checkpoint_path: str, model_version: str = "sam-unspecified") -> None:
        self.checkpoint_path = checkpoint_path
        self.model_version = model_version

    def refine(
        self,
        image_path: str,
        instances: list[DetectedFoodInstance],
    ) -> list[DetectedFoodInstance]:
        """Attach refined mask metadata; raises when SAM runtime/checkpoint is unavailable."""
        _ = image_path
        raise RuntimeError(
            f"SAM refinement requires checkpoint '{self.checkpoint_path}' and segment-anything "
            "installed in a research GPU environment."
        )


def attach_mask_ref(instance: DetectedFoodInstance, mask_ref: str) -> DetectedFoodInstance:
    """Pure helper returning an updated instance linked to a saved mask artifact."""
    return replace(instance, segmentation_mask_ref=mask_ref)
