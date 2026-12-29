"""Intelligent Vietnamese clarification engine (Master Prompt Section 6.5).

Generates concise, high-impact questions to reduce portion and hidden-ingredient uncertainty.
Handles all generated question fields and safely preserves uncertainty when skipped.
"""

from __future__ import annotations

import re
from decimal import Decimal

from app.schemas.analysis import ClarificationQuestion, FoodAnalysisResponse

_PORTION_MULTIPLIERS = {
    "ít": Decimal("0.75"),
    "ít cơm": Decimal("0.75"),
    "nhỏ": Decimal("0.75"),
    "bình thường": Decimal("1.0"),
    "vừa": Decimal("1.0"),
    "nhiều": Decimal("1.30"),
    "nhiều cơm": Decimal("1.30"),
    "lớn": Decimal("1.30"),
}

_CONSUMED_MULTIPLIERS = {
    "không": Decimal("0.0"),
    "một phần": Decimal("0.4"),
    "gần hết": Decimal("0.8"),
    "toàn bộ": Decimal("1.0"),
    "có": Decimal("1.0"),
}

_DEFAULT_BROTH_MULTIPLIERS = {
    "không": Decimal("0.88"),
    "một phần": Decimal("0.92"),
    "gần hết": Decimal("0.97"),
    "toàn bộ": Decimal("1.0"),
}

_BROTH_MULTIPLIERS_BY_DISH = {
    "phở": {
        "không": Decimal("0.88"),
        "một phần": Decimal("0.92"),
        "gần hết": Decimal("0.97"),
        "toàn bộ": Decimal("1.0"),
    },
    "mì quảng": {
        "không": Decimal("0.88"),
        "một phần": Decimal("0.92"),
        "gần hết": Decimal("0.97"),
        "toàn bộ": Decimal("1.0"),
    },
    "mỳ quảng": {
        "không": Decimal("0.88"),
        "một phần": Decimal("0.92"),
        "gần hết": Decimal("0.97"),
        "toàn bộ": Decimal("1.0"),
    },
    "bún bò": {
        "không": Decimal("0.84"),
        "một phần": Decimal("0.90"),
        "gần hết": Decimal("0.96"),
        "toàn bộ": Decimal("1.0"),
    },
    "hủ tiếu": {
        "không": Decimal("0.86"),
        "một phần": Decimal("0.91"),
        "gần hết": Decimal("0.97"),
        "toàn bộ": Decimal("1.0"),
    },
    "bánh canh": {
        "không": Decimal("0.85"),
        "một phần": Decimal("0.90"),
        "gần hết": Decimal("0.96"),
        "toàn bộ": Decimal("1.0"),
    },
    "bún mọc": {
        "không": Decimal("0.86"),
        "một phần": Decimal("0.91"),
        "gần hết": Decimal("0.97"),
        "toàn bộ": Decimal("1.0"),
    },
    "bún cá": {
        "không": Decimal("0.85"),
        "một phần": Decimal("0.90"),
        "gần hết": Decimal("0.96"),
        "toàn bộ": Decimal("1.0"),
    },
}

# Tropical fruits with substantial non-edible peel/seed fraction
_HIGH_WASTE_FRUITS = {
    "sầu riêng": Decimal("0.32"),
    "măng cụt": Decimal("0.32"),
    "mít": Decimal("0.38"),
    "chôm chôm": Decimal("0.48"),
    "mãng cầu": Decimal("0.52"),
    "na ": Decimal("0.52"),
    "nhãn": Decimal("0.55"),
    "vải": Decimal("0.60"),
    "dứa": Decimal("0.60"),
    "thơm": Decimal("0.60"),
    "khóm": Decimal("0.60"),
    "bưởi": Decimal("0.62"),
    "bơ sáp": Decimal("0.72"),
}

_MILK_TEA_SUGAR_MULTIPLIERS = {
    "0%": Decimal("0.68"),
    "30%": Decimal("0.78"),
    "50%": Decimal("0.85"),
    "70%": Decimal("0.92"),
    "100%": Decimal("1.0"),
}

_CONDENSED_MILK_MULTIPLIERS = {
    "không": Decimal("0.55"),
    "ít": Decimal("0.80"),
    "bình thường": Decimal("1.0"),
    "nhiều": Decimal("1.25"),
}

_COOKING_OIL_MULTIPLIERS = {
    "áp chảo / ít dầu": Decimal("0.92"),
    "áp chảo": Decimal("0.92"),
    "ít dầu": Decimal("0.92"),
    "vừa": Decimal("1.0"),
    "chiên ngập dầu": Decimal("1.18"),
}

# Per-piece default weights (g) for countable Vietnamese foods (fixes e.g. Gỏi cuốn 1->4 rolls).
_COUNTABLE_PIECE_PRIORS: dict[str, tuple[Decimal, str, list[str]]] = {
    "gỏi cuốn": (Decimal("80"), "cuốn", ["1 cuốn", "2 cuốn", "3 cuốn", "4 cuốn", "6 cuốn"]),
    "chả giò": (Decimal("45"), "cái", ["2 cái", "3 cái", "4 cái", "6 cái"]),
    "nem rán": (Decimal("45"), "cái", ["2 cái", "3 cái", "4 cái", "6 cái"]),
    "nem nướng": (Decimal("80"), "cái", ["1 cái", "2 cái", "3 cái", "4 cái"]),
    "nem chua": (Decimal("30"), "cái", ["1 cái", "2 cái", "3 cái", "5 cái"]),
    "bánh khọt": (Decimal("36"), "cái", ["3 cái", "5 cái", "8 cái", "10 cái"]),
    "bánh căn": (Decimal("38"), "cái", ["3 cái", "5 cái", "8 cái", "10 cái"]),
    "bánh bột lọc": (Decimal("28"), "cái", ["3 cái", "5 cái", "8 cái", "10 cái"]),
    "bánh bèo": (Decimal("36"), "chén", ["3 chén", "5 chén", "8 chén", "10 chén"]),
    "bò lá lốt": (Decimal("25"), "cuốn", ["3 cuốn", "5 cuốn", "8 cuốn", "10 cuốn"]),
    "bò bía": (Decimal("65"), "cuốn", ["1 cuốn", "2 cuốn", "3 cuốn", "4 cuốn"]),
}

_UNCERTAIN_ANSWERS = frozenset({"", "không chắc", "không rõ", "chưa rõ", "bỏ qua"})


def _parse_custom_number(raw: str, unit_suffix: str) -> Decimal | None:
    cleaned = raw.strip().lower().replace(",", ".")
    match = re.fullmatch(rf"([0-9]+(?:\.[0-9]+)?)\s*(?:{unit_suffix})?", cleaned)
    if not match:
        return None
    val = Decimal(match.group(1))
    return val if val >= 0 else None


class RuleBasedClarificationEngine:
    """Prioritizes a small set of high-impact clarification questions."""

    def generate_questions(
        self,
        analysis: FoodAnalysisResponse,
        *,
        max_questions: int = 4,
    ) -> list[ClarificationQuestion]:
        questions: list[ClarificationQuestion] = []
        dish_text = " ".join(
            [analysis.dish_name or "", *[i.name for i in analysis.food_items]]
        ).lower()

        if "cơm" in dish_text:
            questions.append(
                ClarificationQuestion(
                    field="rice_portion",
                    question="Phần cơm của bạn là ít, bình thường hay nhiều?",
                    options=["Ít cơm", "Bình thường", "Nhiều cơm", "Không chắc"],
                )
            )
        if "sườn" in dish_text:
            questions.append(
                ClarificationQuestion(
                    field="rib_consumed",
                    question="Bạn có ăn hết phần sườn không?",
                    options=["Một phần", "Gần hết", "Toàn bộ", "Không chắc"],
                )
            )
        if "nước mắm" in dish_text:
            questions.append(
                ClarificationQuestion(
                    field="fish_sauce_used",
                    question="Bạn có sử dụng hết nước mắm không?",
                    options=["Không", "Một phần", "Gần hết", "Toàn bộ"],
                )
            )
        if "trà sữa" in dish_text:
            questions.append(
                ClarificationQuestion(
                    field="milk_tea_sugar",
                    question="Bạn chọn mức đường bao nhiêu?",
                    options=["0%", "30%", "50%", "70%", "100%", "Không rõ"],
                )
            )
            questions.append(
                ClarificationQuestion(
                    field="cup_volume_ml",
                    question="Ly của bạn có dung tích bao nhiêu?",
                    options=["350 ml", "500 ml", "700 ml", "Không rõ"],
                )
            )
        if any(
            k in dish_text
            for k in (
                "mì quảng",
                "mỳ quảng",
                "phở",
                "bún",
                "hủ tiếu",
                "bánh canh",
                "mì vịt tiềm",
            )
        ):
            questions.append(
                ClarificationQuestion(
                    field="broth_consumed",
                    question="Bạn có ăn hết phần nước dùng không?",
                    options=["Không", "Một phần", "Gần hết", "Toàn bộ"],
                )
            )
        if any(k in dish_text for k in _HIGH_WASTE_FRUITS):
            questions.append(
                ClarificationQuestion(
                    field="edible_basis",
                    question="Khối lượng bạn ước tính là phần thịt ăn được hay cả vỏ/hạt?",
                    options=["Phần ăn được", "Cả vỏ/hạt", "Không chắc"],
                )
            )
        if "sinh tố" in dish_text or "nước mía" in dish_text or "chè" in dish_text:
            questions.append(
                ClarificationQuestion(
                    field="sweetness_level",
                    question="Bạn chọn mức đường/sữa ngọt như thế nào?",
                    options=["0%", "30%", "50%", "70%", "100%", "Không rõ"],
                )
            )
        if "cà phê sữa" in dish_text or "cafe sữa" in dish_text:
            questions.append(
                ClarificationQuestion(
                    field="condensed_milk",
                    question="Ly cà phê có sử dụng sữa đặc không?",
                    options=["Không", "Ít", "Bình thường", "Nhiều"],
                )
            )
        if "chiên" in dish_text or "xào" in dish_text:
            questions.append(
                ClarificationQuestion(
                    field="cooking_oil",
                    question="Món này được chiên ngập dầu hay áp chảo?",
                    options=["Áp chảo / ít dầu", "Vừa", "Chiên ngập dầu", "Chưa rõ"],
                )
            )
        for piece_key, (_, unit_lbl, opts) in _COUNTABLE_PIECE_PRIORS.items():
            if piece_key in dish_text:
                questions.append(
                    ClarificationQuestion(
                        field="item_count",
                        question=f"Bạn đã ăn khoảng mấy {unit_lbl}?",
                        options=[*opts, "Chưa rõ"],
                    )
                )
                break

        return questions[:max_questions]


def apply_clarification_answers(
    analysis: FoodAnalysisResponse,
    answers: dict[str, str],
) -> FoodAnalysisResponse:
    """Apply user answers to adjust item weights and narrow uncertainty ranges.

    Skipped or uncertain answers leave the original weight and uncertainty untouched.
    """
    updated_items = []
    for item in analysis.food_items:
        name_l = item.name.lower()
        new_weight = item.estimated_weight_g
        new_uncertainty = item.portion_uncertainty
        new_method = item.estimation_method
        adjusted = False

        rice_raw = answers.get("rice_portion", "").strip().lower()
        if "cơm" in name_l and rice_raw not in _UNCERTAIN_ANSWERS:
            custom_g = _parse_custom_number(rice_raw, "g")
            if custom_g is not None:
                new_weight = round(custom_g, 1)
                new_uncertainty = "low"
                new_method = "user_measured"
                adjusted = True
            elif rice_raw in _PORTION_MULTIPLIERS:
                new_weight = round(new_weight * _PORTION_MULTIPLIERS[rice_raw], 1)
                new_uncertainty = "low"
                new_method = "user_adjusted"
                adjusted = True

        rib_ans = answers.get("rib_consumed", "").strip().lower()
        if "sườn" in name_l and rib_ans in _CONSUMED_MULTIPLIERS:
            new_weight = round(new_weight * _CONSUMED_MULTIPLIERS[rib_ans], 1)
            new_uncertainty = "low"
            new_method = "user_adjusted"
            adjusted = True

        sauce_ans = answers.get("fish_sauce_used", "").strip().lower()
        if "nước mắm" in name_l and sauce_ans in _CONSUMED_MULTIPLIERS:
            new_weight = round(new_weight * _CONSUMED_MULTIPLIERS[sauce_ans], 1)
            new_uncertainty = "low"
            new_method = "user_adjusted"
            adjusted = True

        broth_ans = answers.get("broth_consumed", "").strip().lower()
        if broth_ans in _CONSUMED_MULTIPLIERS:
            if any(k in name_l for k in ("nước dùng", "nước lèo")):
                new_weight = round(new_weight * _CONSUMED_MULTIPLIERS[broth_ans], 1)
                new_uncertainty = "low"
                new_method = "user_adjusted"
                adjusted = True
            elif any(
                k in name_l
                for k in (
                    "mì quảng",
                    "mỳ quảng",
                    "phở",
                    "bún",
                    "hủ tiếu",
                    "bánh canh",
                    "mì vịt tiềm",
                )
            ) and not any(
                skip_k in name_l for skip_k in ("sợi ", "bánh phở", "bún tươi")
            ):
                dish_factors = _DEFAULT_BROTH_MULTIPLIERS
                for dish_key, factors in _BROTH_MULTIPLIERS_BY_DISH.items():
                    if dish_key in name_l:
                        dish_factors = factors
                        break
                if broth_ans in dish_factors:
                    new_weight = round(new_weight * dish_factors[broth_ans], 1)
                    new_uncertainty = "medium"
                    new_method = "user_adjusted"
                    adjusted = True

        if "trà sữa" in name_l:
            vol_raw = answers.get("cup_volume_ml", "").strip().lower()
            if vol_raw not in _UNCERTAIN_ANSWERS:
                custom_ml = _parse_custom_number(vol_raw, "ml")
                if custom_ml is not None:
                    new_weight = round(custom_ml, 1)
                    new_uncertainty = "medium"
                    new_method = "user_adjusted"
                    adjusted = True
            sugar_ans = answers.get("milk_tea_sugar", "").strip().lower()
            if sugar_ans in _MILK_TEA_SUGAR_MULTIPLIERS:
                new_weight = round(new_weight * _MILK_TEA_SUGAR_MULTIPLIERS[sugar_ans], 1)
                new_uncertainty = "medium"
                new_method = "user_adjusted"
                adjusted = True

        milk_ans = answers.get("condensed_milk", "").strip().lower()
        if (
            "cà phê sữa" in name_l or "cafe sữa" in name_l
        ) and milk_ans in _CONDENSED_MILK_MULTIPLIERS:
            new_weight = round(new_weight * _CONDENSED_MILK_MULTIPLIERS[milk_ans], 1)
            new_uncertainty = "medium"
            new_method = "user_adjusted"
            adjusted = True

        oil_ans = answers.get("cooking_oil", "").strip().lower()
        if ("chiên" in name_l or "xào" in name_l) and oil_ans in _COOKING_OIL_MULTIPLIERS:
            new_weight = round(new_weight * _COOKING_OIL_MULTIPLIERS[oil_ans], 1)
            new_uncertainty = "medium"
            new_method = "user_adjusted"
            adjusted = True

        edible_ans = answers.get("edible_basis", "").strip().lower()
        if edible_ans in {"cả vỏ/hạt", "ca vo/hat", "whole"}:
            for fruit_key, ratio in _HIGH_WASTE_FRUITS.items():
                if fruit_key in name_l:
                    new_weight = round(new_weight * ratio, 1)
                    new_uncertainty = "medium"
                    new_method = "user_adjusted"
                    adjusted = True
                    break

        sweet_ans = answers.get("sweetness_level", "").strip().lower()
        if (
            any(k in name_l for k in ("sinh tố", "nước mía", "chè"))
            and sweet_ans in _MILK_TEA_SUGAR_MULTIPLIERS
        ):
            new_weight = round(new_weight * _MILK_TEA_SUGAR_MULTIPLIERS[sweet_ans], 1)
            new_uncertainty = "medium"
            new_method = "user_adjusted"
            adjusted = True

        count_raw = answers.get("item_count", "").strip().lower()
        if count_raw not in _UNCERTAIN_ANSWERS:
            parsed_count = _parse_custom_number(count_raw, r"cuốn|cái|chén|miếng|viên")
            if parsed_count is not None and parsed_count > 0:
                for piece_key, (unit_g, _, _) in _COUNTABLE_PIECE_PRIORS.items():
                    if piece_key in name_l:
                        new_weight = round(parsed_count * unit_g, 1)
                        new_uncertainty = "low"
                        new_method = "user_adjusted"
                        adjusted = True
                        break

        if adjusted:
            if new_method == "user_measured":
                rng = (new_weight, new_weight)
            else:
                spread = Decimal("0.10") if new_uncertainty == "low" else Decimal("0.18")
                rng = (
                    round(new_weight * (Decimal("1") - spread), 1),
                    round(new_weight * (Decimal("1") + spread), 1),
                )
            updated_items.append(
                item.model_copy(
                    update={
                        "estimated_weight_g": new_weight,
                        "weight_range_g": rng,
                        "portion_uncertainty": new_uncertainty,
                        "estimation_method": new_method,
                    }
                )
            )
        else:
            updated_items.append(item)

    return analysis.model_copy(update={"food_items": updated_items})
