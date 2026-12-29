"""Monocular depth estimation wrapper enforcing explicit metric vs relative flags."""

from __future__ import annotations

import statistics

from ai.inference.interfaces import DepthSummary


def summarize_depth_region(
    instance_id: str,
    depth_values: list[float],
    *,
    model_version: str,
    is_metric: bool = False,
    calibration_method: str | None = None,
) -> DepthSummary:
    """Compute summary stats over a segmented region's depth values.

    Relative monocular depth MUST keep is_metric=False unless explicitly calibrated.
    """
    if not depth_values:
        raise ValueError("depth_values must not be empty")
    if is_metric and not calibration_method:
        raise ValueError("calibration_method is required when is_metric=True")
    return DepthSummary(
        instance_id=instance_id,
        is_metric=is_metric,
        median_depth=float(statistics.median(depth_values)),
        min_depth=float(min(depth_values)),
        max_depth=float(max(depth_values)),
        model_version=model_version,
        calibration_method=calibration_method,
    )
