"""JSONL dataset manifest validator enforcing anti-leakage & privacy invariants."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

_REQUIRED_FIELDS = ("image_id", "meal_id", "angle", "split", "nutrition_source")
_VALID_SPLITS = frozenset({"train", "val", "test"})
_FORBIDDEN_PATH_TOKENS = ("datasets/private", "user_photos", ".env", "personal_uploads")


def validate_manifest_records(records: list[dict[str, Any]]) -> list[str]:
    """Return a list of validation errors (empty list means valid manifest)."""
    errors: list[str] = []
    seen_images: set[str] = set()
    meal_splits: dict[str, set[str]] = defaultdict(set)

    for idx, rec in enumerate(records, start=1):
        for field in _REQUIRED_FIELDS:
            if not rec.get(field):
                errors.append(f"Row {idx}: missing required field '{field}'")

        img_id = str(rec.get("image_id") or "")
        if img_id in seen_images:
            errors.append(f"Row {idx}: duplicate image_id '{img_id}'")
        elif img_id:
            seen_images.add(img_id)

        split = str(rec.get("split") or "")
        if split and split not in _VALID_SPLITS:
            errors.append(f"Row {idx}: invalid split '{split}' (expected train/val/test)")

        meal_id = str(rec.get("meal_id") or "")
        if meal_id and split in _VALID_SPLITS:
            meal_splits[meal_id].add(split)

        weight = rec.get("measured_weight_g")
        if weight is not None and float(weight) <= 0:
            errors.append(f"Row {idx}: measured_weight_g must be positive, got {weight}")

        path_str = str(rec.get("image_path") or "").replace("\\", "/").lower()
        for tok in _FORBIDDEN_PATH_TOKENS:
            if tok in path_str:
                errors.append(f"Row {idx}: forbidden private path token '{tok}' in image_path")

    for meal_id, splits in sorted(meal_splits.items()):
        if len(splits) > 1:
            errors.append(
                f"DATA LEAKAGE: meal_id '{meal_id}' appears in multiple splits {sorted(splits)}"
            )

    return errors


def validate_manifest_file(path: str | Path) -> list[str]:
    """Load a JSONL manifest file and validate all rows."""
    manifest_path = Path(path)
    records = [
        json.loads(line)
        for line in manifest_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    return validate_manifest_records(records)
