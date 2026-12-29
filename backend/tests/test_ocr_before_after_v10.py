"""Parity tests for bilingual OCR label parser & Before/After meal comparison."""

from decimal import Decimal

from app.services.before_after import compare_before_after_meal
from app.services.ocr_parser import parse_nutrition_label_text


def test_ocr_parser_vietnamese_comma_and_kj_conversion() -> None:
    milk = parse_nutrition_label_text(
        "Khẩu phần: 180 ml\nNăng lượng: 112 kcal\nChất đạm: 5,4 g\n"
        "Carbohydrate: 10,8 g\nChất béo: 5,2 g\nĐường: 7,5 g\nNatri: 85 mg"
    )
    mp = milk["raw_parsed"]
    assert mp["calories_kcal"] == Decimal(112)
    assert mp["protein_g"] == Decimal("5.4")
    assert mp["fiber_g"] is None  # missing stays None

    noodle = parse_nutrition_label_text(
        "Per package\nKhẩu phần: 75 g\nEnergy: 1420 kJ\nProtein: 7.8 g\n"
        "Total Carbohydrates: 46.5 g\nTotal Fat: 13.5 g"
    )
    np_ = noodle["raw_parsed"]
    assert noodle["basis_unit"] == "per_package"
    assert np_["calories_kcal"] == Decimal("339.4")
    assert np_["sugar_g"] is None


def test_before_after_excludes_non_edible_and_flags_anomaly() -> None:
    res = compare_before_after_meal(
        before_items=[{"name": "Cơm tấm sườn trứng", "weight_g": "400"}],
        after_items=[
            {"name": "Cơm tấm sườn trứng", "weight_g": "80", "non_edible_leftover_g": "25"}
        ],
    )
    # 80g left on plate INCLUDING 25g non-edible bones -> 55g edible leftover -> 345g consumed
    assert res["items"][0]["estimated_consumed_g"] == Decimal("345.00")
    assert res["requires_confirmation"] is False

    bad = compare_before_after_meal(
        before_items=[{"name": "Phở bò", "weight_g": "300"}],
        after_items=[{"name": "Phở bò", "weight_g": "350"}],
    )
    assert bad["requires_confirmation"] is True
