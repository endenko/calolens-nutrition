"""Regression tests for multi-dish matching, discrepancy calculation & sample image QC."""

import json
from decimal import Decimal
from pathlib import Path

from app.schemas.analysis import FoodAnalysisResponse, FoodItemPrediction
from app.services.clarification_engine import apply_clarification_answers
from app.services.image_quality import inspect_image_quality
from app.services.nutrition_matcher import (
    _find_best_food,
    compare_composite_vs_components,
    enrich_analysis_with_nutrition,
    resolve_counting_strategy,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
SEED_PATH = REPO_ROOT / "backend" / "app" / "data" / "vietnamese_foods_seed.json"
DEMO_DIR = REPO_ROOT / "datasets" / "demo_samples"


def _load_catalog() -> list[dict]:
    return list(json.loads(SEED_PATH.read_text(encoding="utf-8"))["foods"])


def test_component_records_exist_and_match_precisely() -> None:
    catalog = _load_catalog()
    assert len(catalog) >= 78

    required_ids = {
        "vn_soi_mi_quang",
        "vn_banh_pho",
        "vn_bun_tuoi",
        "vn_trung_luoc",
        "vn_dau_phong_rang",
        "vn_banh_trang_nuong",
        "vn_nuoc_dung_mi_quang",
        "vn_nuoc_dung_pho",
        "vn_rau_song",
        "vn_cha_lua",
        "vn_com_ga_vang",
    }
    catalog_ids = {f["food_id"] for f in catalog}
    assert required_ids <= catalog_ids

    # Exact component names must NOT fall back to composite dishes
    assert _find_best_food("Sợi mì Quảng", catalog)["food_id"] == "vn_soi_mi_quang"
    assert _find_best_food("Nước dùng mì Quảng", catalog)["food_id"] == "vn_nuoc_dung_mi_quang"
    assert _find_best_food("Bánh phở tươi", catalog)["food_id"] == "vn_banh_pho"
    assert _find_best_food("Nước dùng phở bò", catalog)["food_id"] == "vn_nuoc_dung_pho"
    assert _find_best_food("Cơm nấu nước luộc gà", catalog)["food_id"] == "vn_com_ga_vang"
    assert _find_best_food("Mì Quảng", catalog)["food_id"] == "vn_mi_quang"
    # Unverified micronutrients stay None, never coerced to 0
    soi = next(f for f in catalog if f["food_id"] == "vn_soi_mi_quang")
    assert soi["sugar_g"] is None
    assert soi["sodium_mg"] is None


def test_multi_dish_preserves_independent_drink_while_deduping_main_dish() -> None:
    catalog = _load_catalog()
    items = [
        FoodItemPrediction(id="m", name="Cơm gà", estimated_weight_g=Decimal("380")),
        FoodItemPrediction(id="c1", name="Cơm nấu nước luộc gà", estimated_weight_g=Decimal("180")),
        FoodItemPrediction(id="c2", name="Gà nướng", estimated_weight_g=Decimal("150")),
        FoodItemPrediction(id="c3", name="Dưa leo", estimated_weight_g=Decimal("35")),
        FoodItemPrediction(id="d1", name="Trà sữa", estimated_weight_g=Decimal("520")),
    ]
    strategy, kept = resolve_counting_strategy(items, catalog)
    kept_names = [i.name for i in kept]
    assert strategy == "ingredient_breakdown"
    assert "Cơm gà" not in kept_names
    assert "Trà sữa" in kept_names
    assert "Cơm nấu nước luộc gà" in kept_names

    enriched = enrich_analysis_with_nutrition(
        FoodAnalysisResponse(
            analysis_id="multi_drink_01",
            status="needs_confirmation",
            dish_name="Cơm gà + Trà sữa",
            food_items=items,
        ),
        catalog,
    )
    tra_sua = next(i for i in enriched.food_items if i.name == "Trà sữa")
    assert tra_sua.calories_kcal == Decimal("416.0")
    assert enriched.estimated_total_kcal is not None
    assert enriched.estimated_total_kcal > Decimal("900")


def test_calibrated_broth_and_sugar_clarification_factors() -> None:
    # Composite bowl broth factors differ by dish type
    bowls = FoodAnalysisResponse(
        analysis_id="b1",
        status="needs_confirmation",
        food_items=[
            FoodItemPrediction(id="1", name="Phở bò", estimated_weight_g=Decimal("500")),
            FoodItemPrediction(id="2", name="Mì Quảng", estimated_weight_g=Decimal("400")),
            FoodItemPrediction(id="3", name="Bún bò Huế", estimated_weight_g=Decimal("550")),
            FoodItemPrediction(id="4", name="Nước dùng phở bò", estimated_weight_g=Decimal("250")),
            FoodItemPrediction(id="5", name="Trà sữa", estimated_weight_g=Decimal("500")),
        ],
    )
    res = apply_clarification_answers(
        bowls,
        {"broth_consumed": "Không", "milk_tea_sugar": "0%"},
    )
    by_name = {i.name: i.estimated_weight_g for i in res.food_items}
    assert by_name["Phở bò"] == Decimal("440.0")
    assert by_name["Mì Quảng"] == Decimal("352.0")
    assert by_name["Bún bò Huế"] == Decimal("462.0")
    assert by_name["Nước dùng phở bò"] == Decimal("0.0")
    assert by_name["Trà sữa"] == Decimal("340.0")


def test_composite_vs_components_discrepancy_all_four_dishes() -> None:
    catalog = _load_catalog()

    mi_quang = compare_composite_vs_components(
        "vn_mi_quang",
        Decimal("400"),
        [
            ("vn_soi_mi_quang", Decimal("180")),
            ("vn_thit_heo_luoc", Decimal("60")),
            ("vn_tom_luoc", Decimal("30")),
            ("vn_trung_luoc", Decimal("10")),
            ("vn_dau_phong_rang", Decimal("15")),
            ("vn_banh_trang_nuong", Decimal("20")),
            ("vn_nuoc_dung_mi_quang", Decimal("90")),
            ("vn_rau_song", Decimal("40")),
        ],
        catalog,
    )
    assert mi_quang["composite_kcal"] == Decimal("500.0")
    assert mi_quang["components_kcal"] == Decimal("585.3")
    assert mi_quang["delta_kcal"] == Decimal("85.3")

    com_tam = compare_composite_vs_components(
        "vn_com_tam_suon_trung",
        Decimal("400"),
        [
            ("vn_com_trang", Decimal("180")),
            ("vn_suon_nuong", Decimal("120")),
            ("vn_trung_chien", Decimal("50")),
            ("vn_dua_leo", Decimal("30")),
            ("vn_ca_chua", Decimal("30")),
            ("vn_mo_hanh", Decimal("10")),
            ("vn_nuoc_mam_pha", Decimal("20")),
        ],
        catalog,
    )
    assert com_tam["composite_kcal"] == Decimal("740.0")
    assert com_tam["components_kcal"] is not None

    pho_bo = compare_composite_vs_components(
        "vn_pho_bo",
        Decimal("500"),
        [
            ("vn_banh_pho", Decimal("180")),
            ("vn_thit_bo_xao", Decimal("80")),
            ("vn_nuoc_dung_pho", Decimal("250")),
            ("vn_rau_song", Decimal("40")),
        ],
        catalog,
    )
    assert pho_bo["composite_kcal"] == Decimal("440.0")
    assert pho_bo["components_kcal"] is not None

    com_ga = compare_composite_vs_components(
        "vn_com_ga",
        Decimal("380"),
        [
            ("vn_com_ga_vang", Decimal("180")),
            ("vn_ga_nuong", Decimal("150")),
            ("vn_dua_leo", Decimal("35")),
            ("vn_rau_song", Decimal("20")),
            ("vn_nuoc_mam_pha", Decimal("20")),
        ],
        catalog,
    )
    assert com_ga["composite_kcal"] == Decimal("638.4")
    assert com_ga["components_kcal"] is not None


def test_demo_sample_images_pass_pillow_pixel_qc() -> None:
    expected = [
        "mi_quang.jpg",
        "com_tam_suon_trung.jpg",
        "pho_bo.jpg",
        "com_ga_tra_sua.jpg",
    ]
    for name in expected:
        path = DEMO_DIR / name
        assert path.exists(), f"Missing demo sample: {path}"
        report = inspect_image_quality(path.read_bytes())
        assert report.is_usable is True
        assert report.status == "pass", f"{name} warnings: {report.warnings}"
        assert report.width_px is not None and report.width_px >= 640
        assert report.mean_brightness is not None
        assert report.sharpness_score is not None
