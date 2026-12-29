"""Experiment configuration loader and dry-run validator for E0–E14.

Does NOT launch expensive training or fabricate experimental metrics.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent / "configs" / "experiments.yaml"


def load_experiments_config(config_path: Path = DEFAULT_CONFIG_PATH) -> dict[str, Any]:
    """Load and validate the CaloLens E0–E14 experiment specification."""
    data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "experiments" not in data:
        raise ValueError("Invalid experiments.yaml: missing 'experiments' key")
    exp_ids = [e["id"] for e in data["experiments"]]
    if len(exp_ids) != len(set(exp_ids)):
        raise ValueError("Duplicate experiment IDs found in experiments.yaml")
    protocol = data.get("protocol", {})
    if protocol.get("split_grouping") != "meal_id":
        raise ValueError("Anti-leakage protocol requires split_grouping == 'meal_id'")
    return data


def dry_run_summary(config_path: Path = DEFAULT_CONFIG_PATH) -> dict[str, Any]:
    """Return a structured summary of planned experiments without starting training."""
    cfg = load_experiments_config(config_path)
    return {
        "research_title": cfg["research_title"],
        "experiment_count": len(cfg["experiments"]),
        "seeds": cfg["protocol"]["seeds"],
        "split_grouping": cfg["protocol"]["split_grouping"],
        "experiment_ids": [e["id"] for e in cfg["experiments"]],
        "training_executed": False,
    }


if __name__ == "__main__":
    import json

    print(json.dumps(dry_run_summary(), indent=2, ensure_ascii=False))
