"""Descriptive, non-judgmental Daily Insights engine (Master Prompt Section 4.3 F).

Rules:
- Strictly descriptive observations from confirmed meal & water records.
- Never guilt-based, never extreme restriction advice, never medical diagnoses.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any


def generate_daily_insights(
    daily_summary: dict[str, Any],
    *,
    total_water_ml: Decimal = Decimal("0"),
    meal_types_recorded: list[str] | None = None,
) -> list[dict[str, str]]:
    """Return neutral, factual Vietnamese observations for a single day."""
    insights: list[dict[str, str]] = []
    if not daily_summary.get("has_records"):
        insights.append(
            {
                "category": "empty",
                "message": (
                    "Chưa có bữa ăn nào được xác nhận hôm nay. Bạn có thể chụp ảnh món ăn, "
                    "quét mã vạch/nhãn OCR hoặc nhập thủ công khi thuận tiện."
                ),
            }
        )
    else:
        meal_count = int(daily_summary.get("meal_count", 0))
        label_map = {
            "breakfast": "bữa sáng",
            "lunch": "bữa trưa",
            "dinner": "bữa tối",
            "snack": "bữa phụ",
        }
        types_str = ""
        if meal_types_recorded:
            ordered = [
                label_map[m]
                for m in ("breakfast", "lunch", "dinner", "snack")
                if m in meal_types_recorded
            ]
            if ordered:
                types_str = f" ({', '.join(ordered)})"
        insights.append(
            {
                "category": "meals",
                "message": f"Bạn đã ghi nhận {meal_count} bữa ăn đã xác nhận{types_str}.",
            }
        )

        totals = daily_summary.get("totals", {})
        p = totals.get("protein_g")
        c = totals.get("carbs_g")
        f = totals.get("fat_g")
        if p is not None and c is not None and f is not None:
            p_kcal = Decimal(str(p)) * 4
            c_kcal = Decimal(str(c)) * 4
            f_kcal = Decimal(str(f)) * 9
            total_macro_kcal = p_kcal + c_kcal + f_kcal
            if total_macro_kcal > 0:
                p_pct = (p_kcal * 100 / total_macro_kcal).quantize(Decimal("0.1"))
                c_pct = (c_kcal * 100 / total_macro_kcal).quantize(Decimal("0.1"))
                f_pct = (f_kcal * 100 / total_macro_kcal).quantize(Decimal("0.1"))
                insights.append(
                    {
                        "category": "macros",
                        "message": (
                            f"Phân bổ năng lượng từ macros ghi nhận: "
                            f"Đạm {p_pct}% · Tinh bột {c_pct}% · Chất béo {f_pct}%."
                        ),
                    }
                )
        if totals.get("fiber_g") is None:
            insights.append(
                {
                    "category": "data_completeness",
                    "message": (
                        "Một số món hôm nay chưa có dữ liệu chất xơ nên tổng chất xơ "
                        "được giữ trống thay vì gán bằng 0."
                    ),
                }
            )

    if total_water_ml > 0:
        insights.append(
            {
                "category": "hydration",
                "message": f"Lượng nước uống đã ghi nhận hôm nay: {total_water_ml} ml.",
            }
        )
    else:
        insights.append(
            {
                "category": "hydration",
                "message": "Chưa có bản ghi uống nước hôm nay.",
            }
        )

    return insights
