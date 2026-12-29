"""Anti-leakage meal-level dataset splitter (seeds 0, 1, 2)."""

from __future__ import annotations

import random
from collections import defaultdict
from collections.abc import Sequence
from typing import Any


def split_by_meal_id(
    records: Sequence[dict[str, Any]],
    *,
    seed: int = 0,
    train_ratio: float = 0.7,
    val_ratio: float = 0.15,
    meal_id_key: str = "meal_id",
) -> dict[str, list[dict[str, Any]]]:
    """Split records so ALL photos of the same physical meal stay in the same split."""
    if train_ratio <= 0 or val_ratio < 0 or train_ratio + val_ratio >= 1.0:
        raise ValueError("Ratios must satisfy train > 0, val >= 0, train + val < 1")

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for rec in records:
        if meal_id_key not in rec:
            raise ValueError(f"Record missing required grouping key '{meal_id_key}'")
        grouped[str(rec[meal_id_key])].append(rec)

    meal_ids = sorted(grouped.keys())
    rng = random.Random(seed)
    rng.shuffle(meal_ids)

    n = len(meal_ids)
    n_train = max(1, int(n * train_ratio)) if n >= 3 else max(1, n)
    n_val = max(1, int(n * val_ratio)) if n >= 3 else 0
    train_ids = set(meal_ids[:n_train])
    val_ids = set(meal_ids[n_train : n_train + n_val])

    splits: dict[str, list[dict[str, Any]]] = {"train": [], "val": [], "test": []}
    for mid in meal_ids:
        target = "train" if mid in train_ids else ("val" if mid in val_ids else "test")
        splits[target].extend(grouped[mid])
    return splits
