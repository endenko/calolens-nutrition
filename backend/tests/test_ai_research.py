"""Tests for decoupled AI research metrics, anti-leakage splitter, fusion & experiment config."""

from ai.depth_estimation.depth_estimator import summarize_depth_region
from ai.evaluation.metrics import (
    box_iou,
    calorie_range_metrics,
    macro_f1,
    mask_iou_and_dice,
    regression_metrics,
    top_k_accuracy,
)
from ai.evaluation.splitter import split_by_meal_id
from ai.inference.interfaces import BoundingBox, DetectedFoodInstance
from ai.multimodal.hybrid_fusion import fuse_hybrid_outputs
from ai.portion_estimation.volume_estimator import estimate_volume_from_mask_depth
from ai.training.run_experiment import dry_run_summary


def test_ai_metrics_suite() -> None:
    assert top_k_accuracy(["a", "b"], [["a", "c"], ["c", "b"]], k=1) == 0.5
    assert top_k_accuracy(["a", "b"], [["a", "c"], ["c", "b"]], k=2) == 1.0
    assert macro_f1(["a", "b"], ["a", "b"]) == 1.0
    assert box_iou((0, 0, 1, 1), (0, 0, 1, 1)) == 1.0
    iou, dice = mask_iou_and_dice([1, 1, 0, 0], [1, 0, 1, 0])
    assert abs(iou - (1 / 3)) < 1e-9
    assert abs(dice - 0.5) < 1e-9

    reg = regression_metrics([100.0, 200.0], [110.0, 180.0])
    assert reg["mae"] == 15.0
    assert reg["relative_error"] == 0.1

    rng = calorie_range_metrics([500.0, 600.0], [520.0, 500.0], [(450.0, 550.0), (480.0, 580.0)])
    assert rng["within_10pct"] == 0.5
    assert rng["within_20pct"] == 1.0
    assert rng["range_coverage"] == 0.5


def test_anti_leakage_meal_level_splitter() -> None:
    records = [{"meal_id": f"m{i}", "angle": a} for i in range(10) for a in ("top", "side")]
    splits = split_by_meal_id(records, seed=0)
    train_ids = {r["meal_id"] for r in splits["train"]}
    val_ids = {r["meal_id"] for r in splits["val"]}
    test_ids = {r["meal_id"] for r in splits["test"]}
    assert train_ids.isdisjoint(val_ids)
    assert train_ids.isdisjoint(test_ids)
    assert val_ids.isdisjoint(test_ids)
    assert len(train_ids | val_ids | test_ids) == 10


def test_depth_volume_hybrid_and_experiments_config() -> None:
    rel_depth = summarize_depth_region(
        "i1", [0.2, 0.5, 0.8], model_version="depth-v0", is_metric=False
    )
    est = estimate_volume_from_mask_depth("i1", 100.0, rel_depth, bulk_density_g_per_cm3=0.8)
    assert est.uncertainty_level == "high"
    assert est.requires_clarification is True

    fused = fuse_hybrid_outputs(
        instances=[
            DetectedFoodInstance("i1", BoundingBox(0, 0, 0.5, 0.5), "rice", "v1"),
            DetectedFoodInstance("i2", BoundingBox(0.5, 0, 1, 0.5), "pork", "v1"),
        ],
        depth_summaries=[rel_depth],
        portion_estimates=[est],
    )
    assert fused.metadata["counting_strategy"] == "ingredient_breakdown"

    summary = dry_run_summary()
    assert summary["experiment_count"] == 15
    assert summary["training_executed"] is False
