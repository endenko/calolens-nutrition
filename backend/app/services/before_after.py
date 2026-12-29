"""Before & After meal comparison service (Phase 11).

Computes estimated consumed weight while excluding non-edible leftovers and
flagging newly added items or uncertain matches for user confirmation.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from app.services.nutrition_calculator import calculate_consumed_portion
from app.services.vietnamese_search import normalize_vi


def compare_before_after_meal(
    before_items: list[dict[str, Any]],
    after_items: list[dict[str, Any]],
) -> dict[str, Any]:
    """Match before/after items by normalized name and compute estimated consumed grams."""
    after_by_key: dict[str, dict[str, Any]] = {}
    for item in after_items:
        key = normalize_vi(str(item.get("name", "")))
        after_by_key[key] = item

    matched_results: list[dict[str, Any]] = []
    seen_keys: set[str] = set()
    requires_confirmation = False

    for b in before_items:
        name = str(b.get("name", ""))
        key = normalize_vi(name)
        initial_g = Decimal(str(b.get("weight_g", "0")))
        a = after_by_key.get(key)

        if a is None:
            consumed_g = initial_g
            remaining_g = Decimal("0")
            non_edible_g = Decimal("0")
            note = "Không thấy món này trong ảnh sau ăn — giả định đã dùng hết (cần xác nhận)."
            requires_confirmation = True
        else:
            seen_keys.add(key)
            remaining_g = Decimal(str(a.get("weight_g", "0")))
            non_edible_g = Decimal(str(a.get("non_edible_leftover_g", "0")))
            consumed_g = calculate_consumed_portion(
                initial_g, remaining_g, non_edible_leftover_g=non_edible_g
            )
            note = (
                "Đã trừ phần không ăn được (xương/vỏ/nước thừa)."
                if non_edible_g > 0
                else "Ước tính từ chênh lệch trước/sau."
            )
            if remaining_g > initial_g:
                requires_confirmation = True
                note = "Khối lượng sau ăn lớn hơn trước ăn — vui lòng kiểm tra lại."

        matched_results.append(
            {
                "name": name,
                "initial_weight_g": initial_g,
                "remaining_weight_g": remaining_g,
                "non_edible_leftover_g": non_edible_g,
                "estimated_consumed_g": consumed_g,
                "note": note,
            }
        )

    added_items = [
        {
            "name": str(item.get("name", "")),
            "weight_g": Decimal(str(item.get("weight_g", "0"))),
            "note": "Món xuất hiện thêm trong ảnh sau ăn — cần xác nhận.",
        }
        for key, item in after_by_key.items()
        if key not in seen_keys
    ]
    if added_items:
        requires_confirmation = True

    return {
        "items": matched_results,
        "added_items": added_items,
        "is_estimate": True,
        "requires_confirmation": requires_confirmation,
    }
