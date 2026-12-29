"""Deterministic evaluation metrics for CaloLens AI research (Master Prompt Section 14.2)."""

from __future__ import annotations

import math
import statistics
from collections import Counter
from collections.abc import Sequence


def top_k_accuracy(
    y_true: Sequence[str],
    y_pred_ranked: Sequence[Sequence[str]],
    *,
    k: int = 1,
) -> float:
    if not y_true:
        raise ValueError("y_true must not be empty")
    hits = sum(1 for truth, preds in zip(y_true, y_pred_ranked, strict=True) if truth in preds[:k])
    return hits / len(y_true)


def macro_f1(y_true: Sequence[str], y_pred: Sequence[str]) -> float:
    labels = sorted(set(y_true) | set(y_pred))
    if not labels:
        return 0.0
    scores: list[float] = []
    for label in labels:
        tp = sum(1 for t, p in zip(y_true, y_pred, strict=True) if t == label and p == label)
        fp = sum(1 for t, p in zip(y_true, y_pred, strict=True) if t != label and p == label)
        fn = sum(1 for t, p in zip(y_true, y_pred, strict=True) if t == label and p != label)
        denom = 2 * tp + fp + fn
        scores.append((2 * tp / denom) if denom > 0 else 0.0)
    return sum(scores) / len(scores)


def confusion_matrix(
    y_true: Sequence[str],
    y_pred: Sequence[str],
) -> dict[str, dict[str, int]]:
    labels = sorted(set(y_true) | set(y_pred))
    matrix: dict[str, dict[str, int]] = {t: {p: 0 for p in labels} for t in labels}
    for t, p in zip(y_true, y_pred, strict=True):
        matrix[t][p] += 1
    return matrix


def box_iou(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    ix1, iy1 = max(a[0], b[0]), max(a[1], b[1])
    ix2, iy2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    union = area_a + area_b - inter
    return inter / union if union > 0 else 0.0


def mask_iou_and_dice(mask_a: Sequence[int], mask_b: Sequence[int]) -> tuple[float, float]:
    """Compute binary mask IoU and Dice coefficient over flattened 0/1 sequences."""
    if len(mask_a) != len(mask_b):
        raise ValueError("Masks must have identical length")
    inter = sum(1 for a, b in zip(mask_a, mask_b, strict=True) if a and b)
    sum_a = sum(1 for a in mask_a if a)
    sum_b = sum(1 for b in mask_b if b)
    union = sum_a + sum_b - inter
    iou = inter / union if union > 0 else 0.0
    dice = (2.0 * inter / (sum_a + sum_b)) if (sum_a + sum_b) > 0 else 0.0
    return iou, dice


def regression_metrics(y_true: Sequence[float], y_pred: Sequence[float]) -> dict[str, float | None]:
    """Compute MAE, RMSE, MedAE, and relative error (excluding zero ground-truth items)."""
    if not y_true:
        raise ValueError("y_true must not be empty")
    errors = [abs(t - p) for t, p in zip(y_true, y_pred, strict=True)]
    sq_errors = [(t - p) ** 2 for t, p in zip(y_true, y_pred, strict=True)]
    rel = [abs(t - p) / abs(t) for t, p in zip(y_true, y_pred, strict=True) if t != 0]
    return {
        "mae": sum(errors) / len(errors),
        "rmse": math.sqrt(sum(sq_errors) / len(sq_errors)),
        "medae": float(statistics.median(errors)),
        "relative_error": (sum(rel) / len(rel)) if rel else None,
    }


def calorie_range_metrics(
    y_true_kcal: Sequence[float],
    y_pred_kcal: Sequence[float],
    ranges_kcal: Sequence[tuple[float, float]],
) -> dict[str, float]:
    """Compute ±10%/±20% hit rates, range coverage, and average range width."""
    if not y_true_kcal:
        raise ValueError("y_true_kcal must not be empty")
    n = len(y_true_kcal)
    within_10 = sum(
        1 for t, p in zip(y_true_kcal, y_pred_kcal, strict=True) if t > 0 and abs(t - p) / t <= 0.10
    )
    within_20 = sum(
        1 for t, p in zip(y_true_kcal, y_pred_kcal, strict=True) if t > 0 and abs(t - p) / t <= 0.20
    )
    covered = sum(1 for t, (lo, hi) in zip(y_true_kcal, ranges_kcal, strict=True) if lo <= t <= hi)
    avg_width = sum(hi - lo for lo, hi in ranges_kcal) / n
    return {
        "within_10pct": within_10 / n,
        "within_20pct": within_20 / n,
        "range_coverage": covered / n,
        "avg_range_width_kcal": avg_width,
    }


def class_distribution(labels: Sequence[str]) -> dict[str, int]:
    return dict(Counter(labels))
