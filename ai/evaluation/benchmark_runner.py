"""Multi-seed (0, 1, 2) benchmark aggregator & Markdown table renderer for E0–E14.

Never fabricates experimental results — operates strictly on caller-supplied metrics.
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from collections.abc import Sequence
from typing import Any


def aggregate_seed_results(
    runs: Sequence[dict[str, Any]],
) -> dict[str, dict[str, dict[str, float]]]:
    """Group evaluation runs by experiment_id and compute mean & std across seeds."""
    grouped: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for run in runs:
        exp_id = str(run["experiment_id"])
        metrics = run.get("metrics", {})
        for name, val in metrics.items():
            if val is not None:
                grouped[exp_id][name].append(float(val))

    aggregated: dict[str, dict[str, dict[str, float]]] = {}
    for exp_id, metric_map in sorted(grouped.items()):
        aggregated[exp_id] = {}
        for name, values in sorted(metric_map.items()):
            mean = statistics.mean(values)
            std = statistics.stdev(values) if len(values) > 1 else 0.0
            aggregated[exp_id][name] = {
                "mean": round(mean, 4),
                "std": round(std, 4),
                "n_seeds": float(len(values)),
            }
    return aggregated


def format_markdown_table(
    aggregated: dict[str, dict[str, dict[str, float]]],
    metric_columns: Sequence[str] = (
        "top1_accuracy",
        "macro_f1",
        "mask_iou",
        "mae_g",
        "mae_kcal",
    ),
) -> str:
    """Render an honest mean ± std Markdown comparison table."""
    if not aggregated:
        return "_No experimental runs supplied yet._"
    header = "| Experiment | " + " | ".join(metric_columns) + " |"
    sep = "| --- | " + " | ".join("---" for _ in metric_columns) + " |"
    lines = [header, sep]
    for exp_id, stats_map in sorted(aggregated.items()):
        cells = []
        for col in metric_columns:
            entry = stats_map.get(col)
            cells.append(f"{entry['mean']:.4f} ± {entry['std']:.4f}" if entry else "—")
        lines.append(f"| {exp_id} | " + " | ".join(cells) + " |")
    return "\n".join(lines)
