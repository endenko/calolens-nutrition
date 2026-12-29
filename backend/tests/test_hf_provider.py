"""Tests for Hugging Face integration, 150-item catalog, and 38/38 Vietnamese label coverage."""

from __future__ import annotations

import io
import json
from decimal import Decimal
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.core.config import Settings
from app.core.errors import AppError
from app.main import create_app
from app.schemas.nutrition import FoodNutritionRecord, NutrientProfile, ServingConversion
from app.services.ai_provider import ImagePayload
from app.services.hf_provider import (
    DEFAULT_HF_VIET_MODEL,
    VIET_HF_LABEL_MAP,
    HuggingFaceInferenceProvider,
    build_analysis_from_hf_predictions,
    map_hf_label_to_catalog,
)
from app.services.nutrition_calculator import audit_atwater_consistency
from app.services.vietnamese_search import search_foods
from app.services.vlm_providers import (
    UnconfiguredFoodRecognitionProvider,
    get_recognition_provider,
    inspect_ai_runtime,
)

ROOT = Path(__file__).resolve().parents[2]
SEED_PATH = ROOT / "backend" / "app" / "data" / "vietnamese_foods_seed.json"


def _make_jpeg_bytes() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (640, 480), color=(210, 175, 130)).save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def test_150_catalog_covers_all_38_hf_classes_and_atwater_clean() -> None:
    seed = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    foods = seed["foods"]
    assert seed["schema_version"] in {"0.6.0", "0.7.0"}
    assert len(foods) >= 150

    by_id = {f["food_id"]: f for f in foods}
    assert len(VIET_HF_LABEL_MAP) == 38
    for hf_label, (_name_vi, food_id) in VIET_HF_LABEL_MAP.items():
        assert food_id in by_id, f"HF label '{hf_label}' maps to missing food_id '{food_id}'"

    # Check zero Vietnamese homograph regression: Cơm cháy vs Cơm chay
    hit_gion = search_foods("Cơm cháy", foods, limit=3)
    hit_chay = search_foods("Cơm chay", foods, limit=3)
    assert hit_gion[0]["food_id"] == "vn_com_chay_gion"
    assert hit_chay[0]["food_id"] == "vn_com_chay"

    # Atwater check across all 150 items
    flagged = []
    for raw in foods:
        rec = FoodNutritionRecord(
            food_id=raw["food_id"],
            name_vi=raw["name_vi"],
            name_en=raw.get("name_en"),
            aliases=raw.get("aliases", []),
            category=raw["category"],
            preparation_method=raw.get("preparation_method"),
            is_cooked=bool(raw.get("is_cooked", True)),
            is_composite_dish=bool(raw.get("is_composite_dish", False)),
            edible_portion_ratio=Decimal(str(raw["edible_portion_ratio"])),
            density_g_per_ml=(
                Decimal(str(raw["density_g_per_ml"]))
                if raw.get("density_g_per_ml") is not None
                else None
            ),
            nutrients_per_100g=NutrientProfile(
                calories_kcal=Decimal(str(raw["calories_kcal"])),
                protein_g=Decimal(str(raw["protein_g"])),
                carbs_g=Decimal(str(raw["carbs_g"])),
                fat_g=Decimal(str(raw["fat_g"])),
                fiber_g=(
                    Decimal(str(raw["fiber_g"])) if raw.get("fiber_g") is not None else None
                ),
                sugar_g=(
                    Decimal(str(raw["sugar_g"])) if raw.get("sugar_g") is not None else None
                ),
                sodium_mg=(
                    Decimal(str(raw["sodium_mg"])) if raw.get("sodium_mg") is not None else None
                ),
            ),
            data_source=raw["data_source"],
            source_record_id=raw["source_record_id"],
            source_version=raw["source_version"],
            verification_status=raw["verification_status"],
            serving_units=[
                ServingConversion(
                    unit=u["unit"],
                    label_vi=u["label_vi"],
                    grams_per_unit=Decimal(str(u["grams_per_unit"])),
                    source=u["source"],
                )
                for u in raw.get("serving_units", [])
            ],
        )
        chk = audit_atwater_consistency(rec)
        if chk["status"] != "ok":
            flagged.append(chk)
    assert flagged == [], f"Atwater flagged: {flagged}"


def test_hf_label_mapping_diacritics_and_food101() -> None:
    assert map_hf_label_to_catalog("Bánh đa cua") == ("Bánh đa cua Hải Phòng", "vn_banh_da_cua")
    assert map_hf_label_to_catalog("Banh_cu_do") == ("Bánh cu đơ", "vn_banh_cu_do")
    assert map_hf_label_to_catalog("french_fries") == ("Khoai tây chiên", "vn_khoai_tay_chien")
    assert map_hf_label_to_catalog("unknown_alien_dish")[1] is None


def test_build_analysis_honest_uncertainty_and_no_fake_calories() -> None:
    res = build_analysis_from_hf_predictions(
        [
            {"label": "Mi quang", "score": 0.48},
            {"label": "Cao lau", "score": 0.35},
            {"label": "Pho", "score": 0.08},
        ],
        model_version=DEFAULT_HF_VIET_MODEL,
        mode="single_food",
        inference_ms=142.5,
    )
    assert res.status == "needs_confirmation"
    assert res.estimated_total_kcal is None
    assert res.is_partial_result is True
    assert len(res.food_items) == 1
    it = res.food_items[0]
    assert it.matched_food_id == "vn_mi_quang"
    assert it.calories_kcal is None
    assert it.portion_uncertainty == "high"
    assert it.estimation_method == "hf_classifier_serving_prior"
    assert it.recognition_confidence == 0.48
    assert len(it.alternative_names) == 2
    assert any("Thời gian suy luận" in n for n in res.notes)


@pytest.mark.asyncio
async def test_hf_inference_provider_header_auth_and_errors() -> None:
    captured: dict[str, str] = {}

    def ok_handler(request: httpx.Request) -> httpx.Response:
        captured["auth"] = request.headers.get("authorization", "")
        captured["url"] = str(request.url)
        return httpx.Response(
            200,
            json=[
                {"label": "Pho", "score": 0.91},
                {"label": "Bun bo Hue", "score": 0.05},
            ],
        )

    provider = HuggingFaceInferenceProvider(
        "hf_test_secret_token",
        transport=httpx.MockTransport(ok_handler),
    )
    img = ImagePayload(content=_make_jpeg_bytes(), content_type="image/jpeg")
    res = await provider.analyze_image(img, mode="single_food")
    assert captured["auth"] == "Bearer hf_test_secret_token"
    assert "hf_test_secret_token" not in captured["url"]
    assert res.food_items[0].matched_food_id == "vn_pho_bo"
    assert res.is_partial_result is False

    # 503 model warming up -> explicit HF_MODEL_LOADING
    p_503 = HuggingFaceInferenceProvider(
        "hf_test_secret_token",
        transport=httpx.MockTransport(lambda _: httpx.Response(503, json={"error": "loading"})),
    )
    with pytest.raises(AppError) as exc_info:
        await p_503.analyze_image(img)
    assert exc_info.value.code == "HF_MODEL_LOADING"


def test_provider_resolution_and_runtime_status_no_secret_leak() -> None:
    s_local = Settings(ai_vlm_provider="huggingface", hf_token="hf_super_secret")
    assert get_recognition_provider(s_local).provider_name == "huggingface"
    info = inspect_ai_runtime(s_local)
    assert info["configured_settings"]["hf_token_set"] is True
    assert "hf_super_secret" not in json.dumps(info)

    s_api_missing = Settings(ai_vlm_provider="hf_inference", hf_token=None)
    assert isinstance(get_recognition_provider(s_api_missing), UnconfiguredFoodRecognitionProvider)


def test_scan_endpoint_enriches_hf_predictions_deterministically() -> None:
    class MockHFProvider(HuggingFaceInferenceProvider):
        async def analyze_image(
            self,
            image: ImagePayload,
            *,
            locale: str = "vi-VN",
            mode: str = "multi_food",
        ):
            return build_analysis_from_hf_predictions(
                [{"label": "Com tam", "score": 0.89}, {"label": "Pho", "score": 0.04}],
                model_version=DEFAULT_HF_VIET_MODEL,
                mode=mode,
                inference_ms=95.0,
            )

    app = create_app()
    from app.api.v1.analysis import _resolve_provider

    app.dependency_overrides[_resolve_provider] = lambda: MockHFProvider("unused")
    client = TestClient(app)
    resp = client.post(
        "/api/v1/scans",
        headers={"X-Test-User-Id": "11111111-1111-1111-1111-111111111111"},
        files={"file": ("meal.jpg", _make_jpeg_bytes(), "image/jpeg")},
        data={"scan_mode": "vietnamese_food"},
    )
    assert resp.status_code == 201, resp.text
    body = resp.json()
    analysis = body["analysis"]
    assert analysis["dish_name"] == "Cơm tấm sườn trứng"
    assert float(analysis["estimated_total_kcal"]) > 0
    assert body["image_quality"]["ai_provider"] == "hf_inference"
    assert body["image_quality"]["ai_model_version"] == DEFAULT_HF_VIET_MODEL
    assert len(analysis["clarification_questions"]) >= 1
    assert float(analysis["food_items"][0]["estimated_weight_g"]) == 400.0
    assert float(analysis["estimated_total_kcal"]) == 740.0
