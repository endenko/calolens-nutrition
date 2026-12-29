"""Research volume and weight estimators combining mask geometry and depth (E10, E12, E14)."""

from __future__ import annotations

from ai.inference.interfaces import DepthSummary, PortionEstimate


def estimate_volume_from_mask_depth(
    instance_id: str,
    mask_area_cm2: float,
    depth_summary: DepthSummary,
    *,
    bulk_density_g_per_cm3: float,
) -> PortionEstimate:
    """Estimate edible weight from calibrated mask area and depth summary."""
    if mask_area_cm2 <= 0 or bulk_density_g_per_cm3 <= 0:
        raise ValueError("mask_area_cm2 and bulk_density_g_per_cm3 must be positive")
    height_cm = max(0.5, depth_summary.max_depth - depth_summary.min_depth)
    if depth_summary.is_metric:
        est_g = mask_area_cm2 * height_cm * bulk_density_g_per_cm3
        uncertainty = "medium"
        spread = 0.22
        assumptions = (
            f"Metric depth ({depth_summary.calibration_method}), height={height_cm:.2f} cm.",
        )
    else:
        # Relative depth cannot yield absolute volume directly; retain wider band.
        est_g = mask_area_cm2 * 2.0 * bulk_density_g_per_cm3
        uncertainty = "high"
        spread = 0.35
        assumptions = ("Relative depth only (non-metric); fallback height prior=2.0 cm applied.",)
    return PortionEstimate(
        instance_id=instance_id,
        estimated_weight_g=round(est_g, 1),
        lower_weight_g=round(est_g * (1.0 - spread), 1),
        upper_weight_g=round(est_g * (1.0 + spread), 1),
        measurement_unit="g",
        estimation_method="monocular_depth",
        uncertainty_level=uncertainty,
        assumptions=assumptions,
        requires_clarification=not depth_summary.is_metric,
    )
