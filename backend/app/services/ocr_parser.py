"""Bilingual Vietnamese / English nutrition label OCR text parser (Phase 09).

Distinguishes per_100g, per_100ml, per_serving, and per_package.
Preserves raw OCR text and flags suspicious units or inconsistent energy values.
"""

from __future__ import annotations

import re
from decimal import Decimal
from typing import Any, Literal

BasisUnit = Literal["per_100g", "per_100ml", "per_serving", "per_package"]


def _extract_decimal(pattern: str, text: str) -> Decimal | None:
    match = re.search(pattern, text, flags=re.IGNORECASE)
    if not match:
        return None
    raw = match.group(1).replace(",", ".")
    try:
        return Decimal(raw)
    except Exception:
        return None


def parse_nutrition_label_text(
    raw_text: str,
    *,
    consumed_servings: Decimal | None = None,
    consumed_fraction_of_package: Decimal | None = None,
) -> dict[str, Any]:
    """Parse structured nutrition fields from OCR text with honesty warnings."""
    lower = raw_text.lower()
    warnings: list[str] = []

    basis_unit: BasisUnit = "per_serving"
    if re.search(r"per\s*100\s*ml|trên\s*100\s*ml|/\s*100\s*ml", lower):
        basis_unit = "per_100ml"
    elif re.search(r"per\s*100\s*g|trên\s*100\s*g|/\s*100\s*g", lower):
        basis_unit = "per_100g"
    elif re.search(r"per\s*package|mỗi\s*gói|cả\s*gói|nguyên\s*hộp", lower):
        basis_unit = "per_package"

    serving_size_g = _extract_decimal(
        r"(?:serving\s*size|khẩu\s*phần)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*(?:g|ml)", raw_text
    )
    servings_per_package = _extract_decimal(
        r"(?:servings?\s*per\s*(?:package|container)|số\s*khẩu\s*phần)[:\s]*([0-9]+(?:[.,][0-9]+)?)",
        raw_text,
    )
    net_weight_g = _extract_decimal(
        r"(?:net\s*weight|khối\s*lượng\s*tịnh)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*(?:g|ml)", raw_text
    )

    energy_kcal = _extract_decimal(
        r"(?:energy|calories|năng\s*lượng|calo)[^\n\d]{0,20}([0-9]+(?:[.,][0-9]+)?)\s*kcal",
        raw_text,
    )
    energy_kj = _extract_decimal(
        r"(?:energy|năng\s*lượng)[^\n]{0,40}?([0-9]+(?:[.,][0-9]+)?)\s*kj\b",
        raw_text,
    )
    if energy_kcal is None and energy_kj is not None:
        energy_kcal = (energy_kj / Decimal("4.184")).quantize(Decimal("0.1"))
        warnings.append("Chỉ tìm thấy đơn vị kJ; đã quy đổi sang kcal (kJ / 4.184).")
    elif energy_kcal is not None and energy_kj is not None:
        expected_kj = energy_kcal * Decimal("4.184")
        if abs(energy_kj - expected_kj) > max(Decimal("25"), expected_kj * Decimal("0.15")):
            warnings.append("Giá trị kcal và kJ trên nhãn không nhất quán — vui lòng kiểm tra lại.")

    protein_g = _extract_decimal(
        r"(?:protein|chất\s*đạm|đạm)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*g", raw_text
    )
    carbs_g = _extract_decimal(
        r"(?:total\s*carbohydrates?|tổng\s*carbohydrate|carbohydrates?|carbs?|chất\s*bột\s*đường|tinh\s*bột|glucid)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*g",
        raw_text,
    )
    fat_g = _extract_decimal(
        r"(?:total\s*fat|fat|chất\s*béo(?:\s*tổng\s*số)?|lipid)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*g",
        raw_text,
    )
    sat_fat_g = _extract_decimal(
        r"(?:saturated\s*fat|(?:chất\s*)?béo\s*bão\s*hòa)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*g",
        raw_text,
    )
    fiber_g = _extract_decimal(
        r"(?:dietary\s*fiber|fiber|chất\s*xơ(?:\s*tổng\s*số)?)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*g",
        raw_text,
    )
    sugar_g = _extract_decimal(
        r"(?:total\s*sugars?|sugars?|(?<!bột\s)đường(?:\s*tổng\s*số)?)"
        r"[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*g",
        raw_text,
    )
    sodium_mg = _extract_decimal(r"(?:sodium|natri)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*mg", raw_text)

    if (
        energy_kcal is not None
        and protein_g is not None
        and carbs_g is not None
        and fat_g is not None
    ):
        macro_est = protein_g * 4 + carbs_g * 4 + fat_g * 9
        if abs(energy_kcal - macro_est) > max(Decimal("35"), energy_kcal * Decimal("0.25")):
            warnings.append(
                f"Tổng năng lượng từ macros (~{macro_est:.0f} kcal) lệch đáng kể so với nhãn "
                f"({energy_kcal} kcal). Cần xác nhận thủ công."
            )

    if energy_kcal is None:
        warnings.append("Không đọc được giá trị năng lượng (kcal/kJ); cần nhập thủ công.")

    parsed = {
        "basis_unit": basis_unit,
        "serving_size_g": serving_size_g,
        "servings_per_package": servings_per_package,
        "net_weight_g": net_weight_g,
        "calories_kcal": energy_kcal,
        "energy_kj": energy_kj,
        "protein_g": protein_g,
        "carbs_g": carbs_g,
        "fat_g": fat_g,
        "saturated_fat_g": sat_fat_g,
        "fiber_g": fiber_g,
        "sugar_g": sugar_g,
        "sodium_mg": sodium_mg,
    }

    consumed_calories_kcal: Decimal | None = None
    if energy_kcal is not None:
        if consumed_servings is not None and consumed_servings >= 0:
            consumed_calories_kcal = (energy_kcal * consumed_servings).quantize(Decimal("0.1"))
        elif (
            consumed_fraction_of_package is not None
            and servings_per_package is not None
            and consumed_fraction_of_package >= 0
        ):
            consumed_calories_kcal = (
                energy_kcal * servings_per_package * consumed_fraction_of_package
            ).quantize(Decimal("0.1"))

    return {
        "basis_unit": basis_unit,
        "raw_ocr_text": raw_text,
        "raw_parsed": parsed,
        "consumed_calories_kcal": consumed_calories_kcal,
        "warnings": warnings,
        "requires_user_review": True,
    }
