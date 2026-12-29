"""Deep verification for 134 Vietnamese foods, 24 fruits, API endpoints, sync & clarifications."""

import json
import sqlite3
from decimal import Decimal
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app
from app.repositories.sqlite_store import SQLiteStore, reset_store_for_tests
from app.schemas.analysis import FoodAnalysisResponse, FoodItemPrediction
from app.services.clarification_engine import (
    RuleBasedClarificationEngine,
    apply_clarification_answers,
)
from app.services.nutrition_calculator import audit_atwater_consistency
from app.services.nutrition_matcher import (
    _find_best_food,
    _food_to_record,
    enrich_analysis_with_nutrition,
)
from app.services.portion_estimator import estimate_by_serving_prior
from app.services.vietnamese_search import normalize_vi

REPO_ROOT = Path(__file__).resolve().parents[2]
SEED_PATH = REPO_ROOT / "backend" / "app" / "data" / "vietnamese_foods_seed.json"
USER_A = {"X-Test-User-Id": "11111111-1111-1111-1111-111111111111"}


def _load_seed() -> tuple[set[str], list[dict]]:
    data = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    return {c["slug"] for c in data["categories"]}, list(data["foods"])


def test_134_foods_schema_atwater_and_zero_collisions() -> None:
    cats, foods = _load_seed()
    assert len(foods) >= 134
    assert len(cats) == 16
    assert sum(1 for f in foods if f["category"] == "fruits") >= 24

    for food in foods:
        fid = food["food_id"]
        assert food["category"] in cats
        assert food["serving_units"]
        rec = _food_to_record(food)
        aw = audit_atwater_consistency(rec)
        assert aw["status"] == "ok", f"Atwater failed for {fid}: {aw}"

        exact = _find_best_food(food["name_vi"], foods)
        assert exact is not None and exact["food_id"] == fid, f"Exact failed: {fid} -> {exact}"
        stripped = _find_best_food(normalize_vi(food["name_vi"]), foods)
        assert stripped is not None and stripped["food_id"] == fid, (
            f"Stripped failed: {fid} -> {stripped}"
        )
        for alias in food.get("aliases", []):
            hit = _find_best_food(alias, foods)
            assert hit is not None and hit["food_id"] == fid, (
                f"Alias collision: {fid} alias='{alias}' -> {hit['food_id'] if hit else None}"
            )


def test_categories_endpoint_pagination_search_and_calculate_api() -> None:
    reset_store_for_tests(":memory:")
    client = TestClient(create_app())

    cat_resp = client.get("/api/v1/foods/categories")
    assert cat_resp.status_code == 200
    cats = cat_resp.json()["items"]
    assert len(cats) == 16
    assert sum(c["item_count"] for c in cats) >= 134

    p1 = client.get("/api/v1/foods?page=1&page_size=100").json()
    p2 = client.get("/api/v1/foods?page=2&page_size=100").json()
    assert p1["pagination"]["total_items"] >= 134
    assert p1["pagination"]["total_pages"] == 2
    assert len(p1["items"]) == 100
    assert len(p2["items"]) >= 34

    for q, expected_id in [
        ("sapoche", "vn_hong_xiem"),
        ("mãng cầu ta", "vn_na_mang_cau"),
        ("quả roi", "vn_man_roi"),
        ("cóc xanh", "vn_coc"),
        ("dưa lưới", "vn_dua_luoi"),
        ("gà luộc", "vn_ga_luoc"),
        ("bò kho", "vn_bo_kho"),
        ("bánh bao", "vn_banh_bao"),
        ("bún mọc", "vn_bun_moc"),
        ("mì vịt tiềm", "vn_mi_vit_tiem"),
        ("cơm rang dưa bò", "vn_com_rang_dua_bo"),
        ("canh bí đỏ", "vn_canh_bi_do"),
        ("đậu hũ sốt cà chua", "vn_dau_hu_sot_ca"),
        ("trứng vịt lộn", "vn_trung_vit_lon"),
        ("chè thái", "vn_che_thai"),
        ("trà chanh", "vn_tra_chanh"),
        ("sữa đậu nành", "vn_sua_dau_nanh"),
        ("caramen", "vn_banh_flan"),
    ]:
        res = client.get(f"/api/v1/foods/search?q={q}")
        assert res.status_code == 200
        assert res.json()["items"][0]["food_id"] == expected_id, f"Search failed for {q}"

    # Real HTTP calorie calculation (ml -> g using food density_g_per_ml)
    calc_resp = client.post(
        "/api/v1/nutrition/calculate",
        json={"items": [{"food_id": "vn_nuoc_dua_tuoi", "quantity": "300", "unit": "ml"}]},
    )
    assert calc_resp.status_code == 200
    body = calc_resp.json()["items"][0]
    assert Decimal(str(body["edible_weight_g"])) == Decimal("306.00")
    assert Decimal(str(body["nutrients"]["calories_kcal"])) == Decimal("58.1")

    # Compare poached vs grilled chicken (150g)
    ga_luoc = client.post(
        "/api/v1/nutrition/calculate",
        json={"items": [{"food_id": "vn_ga_luoc", "quantity": "150", "unit": "g"}]},
    ).json()["items"][0]
    ga_nuong = client.post(
        "/api/v1/nutrition/calculate",
        json={"items": [{"food_id": "vn_ga_nuong", "quantity": "150", "unit": "g"}]},
    ).json()["items"][0]
    diff = Decimal(str(ga_nuong["nutrients"]["calories_kcal"])) - Decimal(
        str(ga_luoc["nutrients"]["calories_kcal"])
    )
    assert diff == Decimal("30.0")


def test_fruit_edible_basis_broth_and_sweetness_clarifications() -> None:
    _cats, foods = _load_seed()
    engine = RuleBasedClarificationEngine()
    analysis = FoodAnalysisResponse(
        analysis_id="fruit_clarify_01",
        status="needs_confirmation",
        dish_name="Sầu riêng, Bưởi, Măng cụt, Hủ tiếu & Sinh tố bơ",
        food_items=[
            FoodItemPrediction(id="1", name="Sầu riêng", estimated_weight_g=Decimal("300")),
            FoodItemPrediction(id="2", name="Bưởi", estimated_weight_g=Decimal("500")),
            FoodItemPrediction(id="3", name="Măng cụt", estimated_weight_g=Decimal("300")),
            FoodItemPrediction(id="4", name="Hủ tiếu Nam Vang", estimated_weight_g=Decimal("500")),
            FoodItemPrediction(id="5", name="Sinh tố bơ", estimated_weight_g=Decimal("350")),
        ],
    )
    qs = engine.generate_questions(analysis, max_questions=6)
    fields = {q.field for q in qs}
    assert {"edible_basis", "broth_consumed", "sweetness_level"} <= fields

    adjusted = apply_clarification_answers(
        analysis,
        {
            "edible_basis": "Cả vỏ/hạt",
            "broth_consumed": "Không",
            "sweetness_level": "0%",
        },
    )
    enriched = enrich_analysis_with_nutrition(adjusted, foods)
    by_name = {i.name: i for i in enriched.food_items}
    # 300 * 0.32 = 96g -> 96 * 1.47 = 141.1 kcal (prevents 441.0 kcal overestimate!)
    assert by_name["Sầu riêng"].estimated_weight_g == Decimal("96.0")
    assert by_name["Sầu riêng"].calories_kcal == Decimal("141.1")
    # 500 * 0.62 = 310g -> 310 * 0.38 = 117.8 kcal
    assert by_name["Bưởi"].estimated_weight_g == Decimal("310.0")
    assert by_name["Bưởi"].calories_kcal == Decimal("117.8")
    # 300 * 0.32 = 96g -> 96 * 0.73 = 70.1 kcal
    assert by_name["Măng cụt"].estimated_weight_g == Decimal("96.0")
    assert by_name["Măng cụt"].calories_kcal == Decimal("70.1")
    # Hủ tiếu broth excluded: 500 * 0.86 = 430g
    assert by_name["Hủ tiếu Nam Vang"].estimated_weight_g == Decimal("430.0")
    # Sinh tố bơ 0% sugar: 350 * 0.68 = 238g
    assert by_name["Sinh tố bơ"].estimated_weight_g == Decimal("238.0")

    # Skip leaves original weight intact
    skipped = apply_clarification_answers(analysis, {"edible_basis": "Không chắc"})
    assert skipped.food_items[0].estimated_weight_g == Decimal("300")


def test_idempotent_seed_sync_preserves_verified_rows_and_adds_new_foods(tmp_path: Path) -> None:
    db_file = tmp_path / "sync_test.db"
    # Pre-create store, verify one food, delete another seed row, then reopen store
    s1 = SQLiteStore(str(db_file))
    s1.verify_food("vn_com_trang", "verified")
    conn = sqlite3.connect(str(db_file))
    conn.execute("DELETE FROM foods WHERE food_id = 'vn_hong_xiem'")
    conn.commit()
    conn.close()

    # Reopen should restore missing seed row WITHOUT overwriting admin-verified row
    s2 = SQLiteStore(str(db_file))
    assert s2.get_food("vn_hong_xiem") is not None
    assert s2.get_food("vn_com_trang")["verification_status"] == "verified"
    _items, total = s2.list_foods(page=1, page_size=10)
    assert total >= 134


def test_portion_estimator_priors_cover_common_vn_dishes_and_fruits() -> None:
    for name in [
        "Mì Quảng",
        "Hủ tiếu Nam Vang",
        "Bánh canh cua",
        "Bánh mì thịt",
        "Bánh xèo",
        "Xôi xéo",
        "Cháo gà",
        "Gỏi cuốn",
        "Chả giò",
        "Bò kho",
        "Thịt kho tàu",
        "Cá kho tộ",
        "Canh chua cá",
        "Sầu riêng",
        "Bưởi",
        "Ổi",
        "Cam tươi",
        "Măng cụt",
        "Na / Mãng cầu ta",
        "Hồng xiêm",
        "Nước mía",
        "Nước dừa tươi",
        "Sinh tố bơ",
        "Chè ba màu",
    ]:
        est = estimate_by_serving_prior(name, size="medium")
        assert est.uncertainty_level == "medium", f"Expected documented prior for '{name}'"
        assert est.lower_weight_g < est.estimated_weight_g < est.upper_weight_g
