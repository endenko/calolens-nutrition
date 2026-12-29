"""Deterministic AI Nutrition Assistant backed strictly by confirmed user records.

Rules:
- Answers numeric questions using actual confirmed meals only (timezone-aware).
- Never invents missing meals.
- Supports daily protein, lunch contents, highest-calorie item, week-over-week comparison,
  and deterministic portion swap simulation.
- Refuses medical diagnoses, extreme calorie restriction advice, and unsafe guidance
  for minors, pregnancy, eating disorders, or medical conditions.
"""

from __future__ import annotations

import re
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal
from typing import Any

from app.services.nutrition_calculator import (
    calculate_daily_totals,
    calculate_food_calories,
    calculate_weekly_summary,
    to_local_date_str,
)
from app.services.vietnamese_search import normalize_vi

_SENSITIVE_SAFETY_TERMS = (
    "nhịn ăn",
    "bỏ bữa hoàn toàn",
    "chán ăn",
    "ăn kiêng cực đoan",
    "dưới 800 kcal",
    "500 kcal",
    "mang thai",
    "có bầu",
    "tiểu đường",
    "suy thận",
    "chẩn đoán",
    "thuốc giảm cân",
    "rối loạn ăn uống",
    "trẻ em",
)


def _week_summary(meals: list[dict[str, Any]], dates: list[str], tz_name: str) -> dict[str, Any]:
    entries = [calculate_daily_totals(meals, target_date=d, tz_name=tz_name) for d in dates]
    return calculate_weekly_summary(entries)


def answer_nutrition_question(
    question: str,
    *,
    meals: list[dict[str, Any]],
    target_date: str,
    tz_name: str = "Asia/Ho_Chi_Minh",
    week_dates: list[str] | None = None,
) -> dict[str, Any]:
    """Answer a Vietnamese nutrition history question deterministically."""
    q_norm = normalize_vi(question)

    for term in _SENSITIVE_SAFETY_TERMS:
        if normalize_vi(term) in q_norm:
            return {
                "answer": (
                    "CaloLens chỉ cung cấp thông tin dinh dưỡng tham khảo dựa trên nhật ký "
                    "đã xác nhận, không thay thế tư vấn y tế, chẩn đoán bệnh hoặc hướng dẫn "
                    "ăn kiêng hạn chế cực đoan. Với tình trạng sức khỏe đặc biệt, mang thai, "
                    "trẻ vị thành niên hoặc rối loạn ăn uống, bạn nên trao đổi với bác sĩ hoặc "
                    "chuyên gia dinh dưỡng."
                ),
                "source": "safety_guardrail",
                "is_medical_advice": False,
                "data": None,
            }

    today_summary = calculate_daily_totals(meals, target_date=target_date, tz_name=tz_name)
    totals = today_summary["totals"]

    # Swap simulation: e.g. "Nếu thay 180g cơm bằng 120g..." or generic swap with grams
    if "neu thay" in q_norm or "thay the" in q_norm:
        grams = [Decimal(m) for m in re.findall(r"([0-9]+(?:\.[0-9]+)?)\s*g\b", q_norm)]
        if len(grams) >= 2:
            # Use white rice baseline (130 kcal / 100g) only as explicit stated illustration
            kcal_per_100 = Decimal("130")
            before_kcal = calculate_food_calories(grams[0], kcal_per_100)
            after_kcal = calculate_food_calories(grams[1], kcal_per_100)
            assert before_kcal is not None and after_kcal is not None
            delta = after_kcal - before_kcal
            sign = "+" if delta > 0 else ""
            msg = (
                f"Giả định cùng thực phẩm nền (~130 kcal/100g, ví dụ cơm trắng), "
                f"đổi từ {grams[0]} g sang {grams[1]} g sẽ thay đổi khoảng {sign}{delta} kcal "
                f"(từ ~{before_kcal} kcal sang ~{after_kcal} kcal)."
            )
            return {
                "answer": msg,
                "source": "deterministic_swap_simulation",
                "is_medical_advice": False,
                "data": {
                    "from_g": str(grams[0]),
                    "to_g": str(grams[1]),
                    "from_kcal": str(before_kcal),
                    "to_kcal": str(after_kcal),
                    "delta_kcal": str(delta),
                },
            }
        return {
            "answer": (
                "Để tính chênh lệch khi thay đổi khẩu phần, vui lòng nêu rõ hai khối lượng "
                "(ví dụ: 'Nếu thay 180g cơm bằng 120g thì thay đổi bao nhiêu?')."
            ),
            "source": "deterministic_swap_simulation",
            "is_medical_advice": False,
            "data": None,
        }

    # Week-over-week comparison
    if "so sanh" in q_norm and "tuan" in q_norm:
        end = date.fromisoformat(target_date)
        curr_dates = week_dates or [(end - timedelta(days=o)).isoformat() for o in range(6, -1, -1)]
        first_curr = date.fromisoformat(curr_dates[0])
        prev_dates = [(first_curr - timedelta(days=o)).isoformat() for o in range(7, 0, -1)]
        curr_sum = _week_summary(meals, curr_dates, tz_name)
        prev_sum = _week_summary(meals, prev_dates, tz_name)
        if curr_sum["recorded_days"] == 0 and prev_sum["recorded_days"] == 0:
            msg = "Chưa có dữ liệu bữa ăn đã xác nhận trong cả tuần này và tuần trước để so sánh."
        else:
            msg = (
                f"Tuần này ({curr_sum['recorded_days']}/7 ngày có ghi nhận): "
                f"TB {curr_sum['average_calories_kcal']} kcal/ngày. "
                f"Tuần trước ({prev_sum['recorded_days']}/7 ngày có ghi nhận): "
                f"TB {prev_sum['average_calories_kcal']} kcal/ngày."
            )
        return {
            "answer": msg,
            "source": "confirmed_meals",
            "is_medical_advice": False,
            "data": {"current_week": curr_sum, "previous_week": prev_sum},
        }

    if "protein" in q_norm or "dam" in q_norm:
        val = totals.get("protein_g")
        if not today_summary["has_records"]:
            msg = f"Ngày {target_date} bạn chưa ghi nhận bữa ăn nào."
        elif val is None:
            msg = (
                f"Ngày {target_date} có {today_summary['meal_count']} bữa "
                "nhưng chưa có dữ liệu protein."
            )
        else:
            msg = (
                f"Hôm nay ({target_date}) bạn đã ghi nhận khoảng {val} g protein "
                f"từ {today_summary['meal_count']} bữa ăn đã xác nhận."
            )
        return {
            "answer": msg,
            "source": "confirmed_meals",
            "is_medical_advice": False,
            "data": today_summary,
        }

    if "bua trua" in q_norm or "lunch" in q_norm:
        lunches = [
            m
            for m in meals
            if m.get("meal_type") == "lunch"
            and to_local_date_str(m.get("consumed_at"), tz_name) == target_date
        ]
        if not lunches:
            msg = f"Chưa có bữa trưa nào được xác nhận cho ngày {target_date}."
        else:
            names = [i["item_name"] for m in lunches for i in m.get("items", [])]
            msg = "Bữa trưa đã xác nhận gồm: " + (
                ", ".join(names) if names else "(chưa có món chi tiết)"
            )
        return {
            "answer": msg,
            "source": "confirmed_meals",
            "is_medical_advice": False,
            "data": {"meals": lunches},
        }

    if "nhieu nang luong" in q_norm or "calo cao nhat" in q_norm:
        day_items = [
            i
            for m in meals
            if to_local_date_str(m.get("consumed_at"), tz_name) == target_date
            for i in m.get("items", [])
            if i.get("snapshot_nutrients", {}).get("calories_kcal") is not None
        ]
        if not day_items:
            msg = f"Chưa có món ăn nào có số kcal đã xác nhận trong ngày {target_date}."
            return {
                "answer": msg,
                "source": "confirmed_meals",
                "is_medical_advice": False,
                "data": None,
            }
        top = max(day_items, key=lambda x: Decimal(str(x["snapshot_nutrients"]["calories_kcal"])))
        kcal = top["snapshot_nutrients"]["calories_kcal"]
        msg = (
            f"Món đóng góp nhiều năng lượng nhất ngày {target_date} là "
            f"{top['item_name']} (~{kcal} kcal)."
        )
        return {"answer": msg, "source": "confirmed_meals", "is_medical_advice": False, "data": top}

    if "tuan" in q_norm or "thuong an" in q_norm:
        end = date.fromisoformat(target_date)
        days = week_dates or [(end - timedelta(days=o)).isoformat() for o in range(6, -1, -1)]
        day_set = set(days)
        week_meals = [
            m for m in meals if to_local_date_str(m.get("consumed_at"), tz_name) in day_set
        ]
        item_counts = Counter(i["item_name"] for m in week_meals for i in m.get("items", []))
        top_foods = [{"name": n, "count": c} for n, c in item_counts.most_common(5)]
        weekly = _week_summary(meals, days, tz_name)
        msg = (
            f"Trong {weekly['recorded_days']}/{weekly['total_days']} ngày có ghi nhận, "
            f"trung bình ước tính là {weekly['average_calories_kcal']} kcal/ngày."
            if weekly["recorded_days"] > 0
            else "Chưa có bữa ăn nào được ghi nhận trong khoảng thời gian này."
        )
        return {
            "answer": msg,
            "source": "confirmed_meals",
            "is_medical_advice": False,
            "data": {"weekly": weekly, "top_foods": top_foods},
        }

    return {
        "answer": (
            f"Ngày {target_date} có {today_summary['meal_count']} bữa ăn đã xác nhận "
            f"(ước tính {totals.get('calories_kcal')} kcal). Bạn có thể hỏi về protein, bữa trưa, "
            "món nhiều năng lượng nhất, so sánh tuần hoặc đổi khẩu phần."
        ),
        "source": "confirmed_meals",
        "is_medical_advice": False,
        "data": today_summary,
    }
