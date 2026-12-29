"""Unit tests for GS1 barcode validation & Open Food Facts null-preserving parser."""

import pytest

from app.services.barcode_lookup import is_valid_gs1_barcode, parse_off_product


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("8934563138165", True),   # Hao Hao Mi Tom Chua Cay (EAN-13)
        ("8936017360221", True),   # CHIN-SU chili sauce (EAN-13)
        ("3017620422003", True),   # Nutella (EAN-13)
        ("5449000000996", True),   # Coca-Cola (EAN-13)
        ("8934563138164", False),  # bad check digit
        ("12345", False),          # invalid length
        ("abc", False),            # non-numeric
    ],
)
def test_gs1_barcode_validation(code: str, expected: bool) -> None:
    assert is_valid_gs1_barcode(code) is expected


def test_parse_off_product_preserves_missing_as_none_and_converts_salt() -> None:
    payload = {
        "status": 1,
        "product": {
            "product_name": "Hảo Hảo Tôm Chua Cay",
            "brands": "Acecook",
            "serving_size": "77 g",
            "serving_quantity": 77,
            "nutriments": {
                "energy-kcal_100g": 454.5,
                "proteins_100g": 10.39,
                "carbohydrates_100g": 63.64,
                "fat_100g": 18.18,
                "salt_100g": 4.2,
                # fiber_g & sugars_100g intentionally absent -> MUST remain None
            },
        },
    }
    parsed = parse_off_product("8934563138165", payload)
    assert parsed is not None
    assert parsed["data_source"] == "open_food_facts"
    assert parsed["is_estimate"] is False
    n = parsed["nutrients_per_100g"]
    assert n["calories_kcal"] == 454.5
    assert n["fiber_g"] is None
    assert n["sugar_g"] is None
    assert n["sodium_mg"] == pytest.approx(1652.3, abs=0.2)


def test_parse_off_product_returns_none_when_not_found() -> None:
    assert parse_off_product("8934563138165", {"status": 0}) is None
