"""Hybrid fusion of segmentation instances, VLM semantics, and depth (E11, E12)."""

from __future__ import annotations

from ai.inference.interfaces import (
    DepthSummary,
    DetectedFoodInstance,
    HybridInferenceResult,
    PortionEstimate,
    VLMFoodHypothesis,
)


def fuse_hybrid_outputs(
    *,
    instances: list[DetectedFoodInstance],
    vlm_hypothesis: VLMFoodHypothesis | None = None,
    depth_summaries: list[DepthSummary] | None = None,
    portion_estimates: list[PortionEstimate] | None = None,
    prefer_ingredient_breakdown: bool = True,
) -> HybridInferenceResult:
    """Combine multi-modal model outputs with explicit anti-double-counting metadata."""
    strategy = (
        "ingredient_breakdown"
        if prefer_ingredient_breakdown and len(instances) >= 2
        else "composite_dish"
    )
    metadata = {
        "counting_strategy": strategy,
        "instance_count": str(len(instances)),
        "has_vlm": str(vlm_hypothesis is not None).lower(),
        "has_depth": str(bool(depth_summaries)).lower(),
    }
    return HybridInferenceResult(
        instances=tuple(instances),
        vlm_hypothesis=vlm_hypothesis,
        depth_summaries=tuple(depth_summaries or ()),
        portion_estimates=tuple(portion_estimates or ()),
        metadata=metadata,
    )
