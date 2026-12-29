"""Comprehensive quality, matching, homograph, pagination & nutrition audit for 112 VN foods."""

import json
from decimal import Decimal
from pathlib import Path

from fastapi.testclient import TestClient

from app.api.v1.analysis import _list_all_foods
from app.main import create_app
from app.repositories.sqlite_store import get_store, reset_store_for_tests
from app.schemas.analysis import FoodAnalysisResponse, FoodItemPrediction
from app.schemas.nutrition import ServingConversion
from app.services.nutrition_calculator import (
    audit_atwater_consistency,
    calculate_food_macros,
    convert_serving_to_grams,
)
from app.services.nutrition_matcher import (
    _find_best_food,
    _food_to_record,
    enrich_analysis_with_nutrition,
    resolve_counting_strategy,
)
from app.services.vietnamese_search import normalize_vi

REPO_ROOT = Path(__file__).resolve().parents[2]
SEED_PATH = REPO_ROOT / "backend" / "app" / "data" / "vietnamese_foods_seed.json"
USER_A = {"X-Test-User-Id": "11111111-1111-1111-1111-111111111111"}


def _load_seed() -> tuple[set[str], list[dict]]:
    data = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    return {c["slug"] for c in data["categories"]}, list(data["foods"])


def test_catalog_112_schema_uniqueness_atwater_and_units() -> None:
    cats, foods = _load_seed()
    assert len(foods) >= 112
    assert len(cats) == 16

    fruits = [f for f in foods if f["category"] == "fruits"]
    assert len(fruits) >= 18

    seen_ids: set[str] = set()
    seen_src: set[str] = set()
    for food in foods:
        fid = food["food_id"]
        assert fid not in seen_ids, f"Duplicate food_id: {fid}"
        seen_ids.add(fid)

        srid = food["source_record_id"]
        assert srid not in seen_src, f"Duplicate source_record_id: {srid}"
        seen_src.add(srid)

        assert food["category"] in cats, f"Unknown category: {food['category']}"
        assert food["serving_units"], f"Missing serving_units for {fid}"

        rec = _food_to_record(food)
        aw = audit_atwater_consistency(rec)
        assert aw["status"] == "ok", f"Atwater mismatch for {fid}: {aw}"

        # Peel/seed fruits MUST document edible_portion_ratio < 1.0
        if fid in {"vn_sau_rieng", "vn_chom_chom", "vn_nhan", "vn_vai", "vn_mang_cut", "vn_buoi"}:
            assert Decimal(str(food["edible_portion_ratio"])) < Decimal("0.70")

        for su in food["serving_units"]:
            conv = ServingConversion(
                unit=su["unit"],
                grams_per_unit=Decimal(str(su["grams_per_unit"])),
                source=su["source"],
            )
            grams = convert_serving_to_grams(Decimal("1"), conv.unit, conversion=conv)
            calc = calculate_food_macros(rec, grams, is_estimate=True)
            assert calc.nutrients.calories_kcal is not None
            assert calc.nutrients.calories_kcal >= 0
            # Unverified micronutrients MUST remain None, never silently coerced to 0
            if food["sugar_g"] is None:
                assert calc.nutrients.sugar_g is None
            if food["sodium_mg"] is None:
                assert calc.nutrients.sodium_mg is None


def test_all_112_foods_zero_name_and_alias_collisions() -> None:
    _cats, foods = _load_seed()
    for food in foods:
        fid = food["food_id"]
        exact = _find_best_food(food["name_vi"], foods)
        assert exact is not None and exact["food_id"] == fid, (
            f"Exact match failed for {fid} ({food['name_vi']}): {exact}"
        )

        stripped = _find_best_food(normalize_vi(food["name_vi"]), foods)
        assert stripped is not None and stripped["food_id"] == fid, (
            f"Stripped match failed for {fid}: {stripped}"
        )

        for alias in food.get("aliases", []):
            hit = _find_best_food(alias, foods)
            assert hit is not None and hit["food_id"] == fid, (
                f"Alias collision for {fid} alias='{alias}' -> {hit['food_id'] if hit else None}"
            )


def test_vietnamese_homograph_and_regional_alias_discrimination() -> None:
    _cats, foods = _load_seed()
    expected = {
        "bơ": "vn_bo_trai",
        "bò": "vn_thit_bo_xao",
        "thịt bò": "vn_thit_bo_xao",
        "dứa": "vn_dua_thom",
        "thơm": "vn_dua_thom",
        "khóm": "vn_dua_thom",
        "dưa leo": "vn_dua_leo",
        "nước dừa": "vn_nuoc_dua_tuoi",
        "nước mía": "vn_nuoc_mia",
        "nem rán": "vn_cha_gio",
        "chả giò": "vn_cha_gio",
        "chả lụa": "vn_cha_lua",
        "bún đậu": "vn_bun_dau_mam_tom",
        "bánh xèo": "vn_banh_xeo",
        "xôi xéo": "vn_xoi_xeo",
        "hủ tiếu": "vn_hu_tieu",
        "măng cụt": "vn_mang_cut",
        "sầu riêng": "vn_sau_rieng",
    }
    for query, expected_id in expected.items():
        hit = _find_best_food(query, foods)
        assert hit is not None and hit["food_id"] == expected_id, (
            f"Query '{query}' expected {expected_id}, got {hit['food_id'] if hit else None}"
        )


def test_multi_dish_with_dessert_and_fruit_and_pagination_past_100() -> None:
    reset_store_for_tests(":memory:")
    client = TestClient(create_app())

    p1 = client.get("/api/v1/foods?page=1&page_size=100", headers=USER_A).json()
    p2 = client.get("/api/v1/foods?page=2&page_size=100", headers=USER_A).json()
    assert p1["pagination"]["total_items"] >= 112
    assert len(p1["items"]) == 100
    assert len(p2["items"]) >= 12

    all_foods = _list_all_foods(get_store(), USER_A["X-Test-User-Id"])
    assert len(all_foods) >= 112

    # Main dish + separate components + independent drink + dessert + fruit
    items = [
        FoodItemPrediction(id="m", name="Bún đậu mắm tôm", estimated_weight_g=Decimal("380")),
        FoodItemPrediction(id="c1", name="Bún tươi", estimated_weight_g=Decimal("180")),
        FoodItemPrediction(id="c2", name="Đậu phụ", estimated_weight_g=Decimal("100")),
        FoodItemPrediction(id="c3", name="Chả lụa / Giò lụa", estimated_weight_g=Decimal("60")),
        FoodItemPrediction(id="d1", name="Nước mía", estimated_weight_g=Decimal("350")),
        FoodItemPrediction(id="s1", name="Chè ba màu", estimated_weight_g=Decimal("280")),
        FoodItemPrediction(id="f1", name="Ổi", estimated_weight_g=Decimal("150")),
    ]
    strategy, kept = resolve_counting_strategy(items, all_foods)
    kept_names = [i.name for i in kept]
    assert strategy == "ingredient_breakdown"
    assert "Bún đậu mắm tôm" not in kept_names
    assert {"Nước mía", "Chè ba màu", "Ổi"} <= set(kept_names)

    enriched = enrich_analysis_with_nutrition(
        FoodAnalysisResponse(
            analysis_id="combo_vn_112",
            status="needs_confirmation",
            dish_name="Bún đậu + Nước mía + Chè ba màu + Ổi",
            food_items=items,
        ),
        all_foods,
    )
    # 180*1.10 (198) + 100*0.76 (76) + 60*2.15 (129) + 350*0.78 (273)
    # + 280*1.32 (369.6) + 150*0.68 (102) = 1147.6 kcal
    assert enriched.estimated_total_kcal == Decimal("1147.6")
