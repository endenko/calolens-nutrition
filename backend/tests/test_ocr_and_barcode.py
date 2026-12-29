"""Nutrition label OCR parser and retail barcode validation tests."""

from decimal import Decimal

from fastapi.testclient import TestClient

from app.main import create_app
from app.repositories.sqlite_store import reset_store_for_tests
from app.services.barcode_service import validate_barcode
from app.services.ocr_parser import parse_nutrition_label_text

USER_A = {"X-Test-User-Id": "11111111-1111-1111-1111-111111111111"}


def test_ocr_label_servings_and_half_package_and_warnings() -> None:
    label = (
        "Serving size: 30g\n"
        "Servings per package: 3\n"
        "Energy: 150 kcal\n"
        "Protein: 4g\n"
        "Total Carbohydrates: 22g\n"
        "Total Fat: 5g\n"
    )
    whole = parse_nutrition_label_text(label, consumed_fraction_of_package=Decimal("1"))
    half = parse_nutrition_label_text(label, consumed_fraction_of_package=Decimal("0.5"))
    assert whole["consumed_calories_kcal"] == Decimal("450.0")
    assert half["consumed_calories_kcal"] == Decimal("225.0")
    assert whole["raw_ocr_text"] == label
    assert whole["requires_user_review"] is True

    # Inconsistent kJ vs kcal triggers warning
    bad_label = "Energy: 100 kcal (2000 kJ)\nProtein: 2g\nCarbs: 10g\nFat: 1g"
    parsed_bad = parse_nutrition_label_text(bad_label)
    assert any("không nhất quán" in w for w in parsed_bad["warnings"])


def test_barcode_validation_and_unknown_honest_404() -> None:
    assert validate_barcode("4006381333931").is_valid is True
    assert validate_barcode("4006381333932").is_valid is False
    assert validate_barcode("ABC123").is_valid is False

    reset_store_for_tests(":memory:")
    client = TestClient(create_app())
    assert client.get("/api/v1/barcodes/4006381333932").status_code == 400
    # Valid checksum, absent locally (network lookup fails honestly in isolated test if unavailable)
    resp = client.get("/api/v1/barcodes/4006381333931")
    assert resp.status_code in {200, 404}
    if resp.status_code == 404:
        assert resp.json()["error"]["code"] == "BARCODE_NOT_FOUND"
        assert "nutrition_label_ocr" in resp.json()["error"]["details"]["fallback_options"]
