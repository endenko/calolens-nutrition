"""Image quality, VLM provider honesty, portion strategies, clarification & confirm tests."""

from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.api.v1.analysis import _resolve_provider
from app.main import create_app
from app.repositories.sqlite_store import reset_store_for_tests
from app.schemas.analysis import FoodAnalysisResponse, FoodItemPrediction
from app.services.ai_provider import FoodRecognitionProvider, ImagePayload
from app.services.image_quality import inspect_image_quality
from app.services.nutrition_matcher import resolve_counting_strategy
from app.services.portion_estimator import (
    estimate_by_reference_object,
    estimate_by_segmentation_area,
    estimate_by_serving_prior,
    estimate_multi_angle,
    estimate_user_assisted,
    estimate_with_monocular_depth,
)

USER_A = {"X-Test-User-Id": "11111111-1111-1111-1111-111111111111"}

# Minimal valid 1x1 PNG header bytes
_MINI_PNG = (
    b"\x89PNG\r\n\x1a\n"
    b"\x00\x00\x00\rIHDR\x00\x00\x03\x20\x00\x00\x02\x58\x08\x02\x00\x00\x00" + b"\x00" * 64
)


class _StubVLMProvider(FoodRecognitionProvider):
    @property
    def provider_name(self) -> str:
        return "test_stub"

    @property
    def model_version(self) -> str:
        return "stub-v1"

    async def analyze_image(
        self, image: ImagePayload, *, locale: str = "vi-VN", mode: str = "multi_food"
    ) -> FoodAnalysisResponse:
        return FoodAnalysisResponse(
            analysis_id="scan_test_001",
            status="needs_confirmation",
            dish_name="Cơm tấm sườn trứng",
            food_items=[
                FoodItemPrediction(
                    id="f1",
                    name="Cơm trắng",
                    estimated_weight_g=Decimal("180"),
                    weight_range_g=(Decimal("140"), Decimal("220")),
                    portion_uncertainty="medium",
                ),
                FoodItemPrediction(
                    id="f2",
                    name="Sườn nướng",
                    estimated_weight_g=Decimal("120"),
                    weight_range_g=(Decimal("90"), Decimal("150")),
                    portion_uncertainty="high",
                ),
            ],
        )


def test_image_quality_rejects_invalid_and_accepts_png_with_warning() -> None:
    assert inspect_image_quality(b"not an image").status == "reject"
    report = inspect_image_quality(_MINI_PNG)
    assert report.is_usable is True
    assert report.detected_format == "png"
    assert report.width_px == 800
    assert report.height_px == 600


def test_unconfigured_vlm_fails_closed_with_503() -> None:
    reset_store_for_tests(":memory:")
    client = TestClient(create_app())
    resp = client.post(
        "/api/v1/scans",
        headers=USER_A,
        files={"file": ("meal.png", _MINI_PNG, "image/png")},
    )
    assert resp.status_code == 503
    assert resp.json()["error"]["code"] == "AI_PROVIDER_UNCONFIGURED"


def test_scan_clarify_and_idempotent_confirm_flow() -> None:
    reset_store_for_tests(":memory:")
    app = create_app()
    app.dependency_overrides[_resolve_provider] = lambda: _StubVLMProvider()
    client = TestClient(app)

    scan = client.post(
        "/api/v1/scans",
        headers=USER_A,
        files={"file": ("meal.png", _MINI_PNG, "image/png")},
        data={"scan_mode": "multi_food", "meal_type": "lunch"},
    )
    assert scan.status_code == 201
    scan_data = scan.json()
    assert scan_data["status"] == "needs_confirmation"
    # Before confirmation, diary MUST remain empty
    assert client.get("/api/v1/meals", headers=USER_A).json()["items"] == []
    # Deterministic nutrition calculated from seed (180g rice = 234, 120g pork = 300)
    assert Decimal(scan_data["analysis"]["estimated_total_kcal"]) == Decimal("534.0")
    assert len(scan_data["analysis"]["clarification_questions"]) >= 1

    # Apply clarification ("Nhiều cơm" -> 180 * 1.3 = 234g)
    clarified = client.post(
        f"/api/v1/scans/{scan_data['id']}/clarify",
        headers=USER_A,
        json={"answers": {"rice_portion": "Nhiều cơm"}},
    )
    assert clarified.status_code == 200
    rice_item = clarified.json()["analysis"]["food_items"][0]
    assert Decimal(rice_item["estimated_weight_g"]) == Decimal("234.0")
    assert rice_item["portion_uncertainty"] == "low"

    # Confirm twice -> idempotent replay, only 1 meal created
    c1 = client.post(
        f"/api/v1/scans/{scan_data['id']}/confirm",
        headers=USER_A,
        json={"meal_type": "lunch"},
    )
    c2 = client.post(
        f"/api/v1/scans/{scan_data['id']}/confirm",
        headers=USER_A,
        json={"meal_type": "lunch"},
    )
    assert c1.status_code == 200 and c1.json()["idempotent_replay"] is False
    assert c2.status_code == 200 and c2.json()["idempotent_replay"] is True
    assert len(client.get("/api/v1/meals", headers=USER_A).json()["items"]) == 1


def test_anti_double_counting_and_six_portion_strategies() -> None:
    catalog = [
        {
            "name_vi": "Cơm tấm sườn trứng",
            "name_en": "Broken rice",
            "aliases": [],
            "is_composite_dish": True,
        },
        {
            "name_vi": "Cơm trắng",
            "name_en": "White rice",
            "aliases": [],
            "is_composite_dish": False,
        },
        {
            "name_vi": "Sườn nướng",
            "name_en": "Grilled pork",
            "aliases": [],
            "is_composite_dish": False,
        },
    ]
    strategy, kept = resolve_counting_strategy(
        [
            FoodItemPrediction(
                id="1", name="Cơm tấm sườn trứng", estimated_weight_g=Decimal("400")
            ),
            FoodItemPrediction(id="2", name="Cơm trắng", estimated_weight_g=Decimal("180")),
            FoodItemPrediction(id="3", name="Sườn nướng", estimated_weight_g=Decimal("120")),
        ],
        catalog,
    )
    assert strategy == "ingredient_breakdown"
    assert len(kept) == 2

    # All 6 portion strategies
    assert estimate_by_serving_prior("Cơm trắng", size="large").estimated_weight_g > Decimal("200")
    assert estimate_by_reference_object(0.4, 24.0).estimation_method == "reference_object"
    with pytest.raises(ValueError, match="px_per_cm"):
        estimate_by_segmentation_area(
            1000, px_per_cm=None, assumed_thickness_cm=2, bulk_density_g_per_cm3=0.9
        )
    assert (
        estimate_with_monocular_depth(
            Decimal("180"), 1.1, is_metric_calibrated=False
        ).uncertainty_level
        == "high"
    )
    assert estimate_multi_angle(Decimal("180"), Decimal("200")).estimation_method == "multi_angle"
    measured = estimate_user_assisted(Decimal("200"), consumed_pct=Decimal("75"))
    assert measured.estimated_weight_g == Decimal("150.0")
    assert measured.uncertainty_level == "low"
