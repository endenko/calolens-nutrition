"""Personal Food Memory service built from user-confirmed corrections.

Strictly isolated per user and never feeds global model training without explicit consent.
"""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal
from typing import Any

from app.services.vietnamese_search import normalize_vi


def build_personal_suggestions(
    corrections: list[dict[str, Any]],
    *,
    query: str | None = None,
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Aggregate typical confirmed serving sizes per food for a single user."""
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for c in corrections:
        key = normalize_vi(str(c.get("corrected_food_name", "")))
        if not key:
            continue
        if query and normalize_vi(query) not in key:
            continue
        grouped[key].append(c)

    suggestions: list[dict[str, Any]] = []
    for _key, entries in grouped.items():
        latest = entries[0]
        weights = [Decimal(str(e["corrected_weight_g"])) for e in entries]
        avg_weight = (sum(weights, Decimal("0")) / Decimal(len(weights))).quantize(Decimal("0.1"))
        suggestions.append(
            {
                "food_name": latest["corrected_food_name"],
                "suggested_weight_g": avg_weight,
                "serving_unit": latest.get("serving_unit", "g"),
                "correction_count": len(entries),
                "source": "personal_food_memory",
                "requires_confirmation": True,
            }
        )
    suggestions.sort(key=lambda s: (-s["correction_count"], s["food_name"]))
    return suggestions[:limit]
