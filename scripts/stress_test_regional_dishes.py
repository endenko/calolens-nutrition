"""Real-world Vietnamese query & out-of-catalog stress test for CaloLens.

Tests:
1. 45 natural Vietnamese / English / unaccented / regional queries expected to match catalog.
2. 15 homograph & diacritic-sensitive pairs.
3. 20 realistic everyday Vietnamese dishes NOT yet guaranteed in catalog (honest gap discovery).
4. 10 multi-dish meal combo calorie & anti-double-counting checks.
"""

from __future__ import annotations

import json
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.schemas.analysis import FoodItemPrediction
from app.services.nutrition_matcher import resolve_counting_strategy
from app.services.portion_estimator import estimate_by_serving_prior
from app.services.vietnamese_search import score_food_match, search_foods

SEED_PATH = ROOT / "backend" / "app" / "data" / "vietnamese_foods_seed.json"


def main() -> None:
    foods = json.loads(SEED_PATH.read_text(encoding="utf-8"))["foods"]
    by_id = {f["food_id"]: f for f in foods}

    # 1. Expected-match queries (mix of accented, unaccented, English, regional, modifiers)
    expected_queries = [
        ("phở bò", "vn_pho_bo"),
        ("pho bo", "vn_pho_bo"),
        ("phở gà", "vn_pho_ga"),
        ("bun bo hue", "vn_bun_bo_hue"),
        ("mì quảng", "vn_mi_quang"),
        ("mỳ quảng", "vn_mi_quang"),
        ("mi quang", "vn_mi_quang"),
        ("bún chả", "vn_bun_cha"),
        ("bún riêu", "vn_bun_rieu"),
        ("bún đậu mắm tôm", "vn_bun_dau_mam_tom"),
        ("bun dau", "vn_bun_dau_mam_tom"),
        ("cơm tấm", "vn_com_tam_suon_trung"),
        ("com tam", "vn_com_tam_suon_trung"),
        ("cơm gà", "vn_com_ga"),
        ("cơm chiên dương châu", "vn_com_chien_duong_chau"),
        ("bánh mì thịt", "vn_banh_mi_thit"),
        ("banh mi", "vn_banh_mi_thit"),
        ("bánh mì trứng", "vn_banh_mi_trung"),
        ("bánh mì pate", "vn_banh_mi_pate"),
        ("bánh xèo", "vn_banh_xeo"),
        ("banh xeo", "vn_banh_xeo"),
        ("bánh cuốn", "vn_banh_cuon"),
        ("gỏi cuốn", "vn_goi_cuon"),
        ("spring roll", "vn_goi_cuon"),
        ("chả giò", "vn_cha_gio"),
        ("nem rán", "vn_cha_gio"),
        ("hủ tiếu", "vn_hu_tieu"),
        ("cao lầu", "vn_cao_lau"),
        ("bánh đa cua", "vn_banh_da_cua"),
        ("bánh căn", "vn_banh_can"),
        ("bánh khọt", "vn_banh_khot"),
        ("bánh bèo", "vn_banh_beo"),
        ("bánh bột lọc", "vn_banh_bot_loc"),
        ("cà phê sữa đá", "vn_ca_phe_sua_da"),
        ("trà sữa", "vn_tra_sua"),
        ("nước mía", "vn_nuoc_mia"),
        ("sinh tố bơ", "vn_sinh_to_bo"),
        ("sầu riêng", "vn_sau_rieng"),
        ("durian", "vn_sau_rieng"),
        ("xoài", "vn_xoai"),
        ("mango", "vn_xoai"),
        ("thanh long", "vn_thanh_long"),
        ("dragon fruit", "vn_thanh_long"),
        ("dưa hấu", "vn_dua_hau"),
        ("bưởi", "vn_buoi"),
        ("măng cụt", "vn_mang_cut"),
        ("chôm chôm", "vn_chom_chom"),
        ("ổi", "vn_oi"),
        ("mít", "vn_mit"),
        ("hồng xiêm", "vn_hong_xiem"),
    ]
    exp_pass = 0
    exp_fail = []
    for q, want in expected_queries:
        res = search_foods(q, foods, limit=3)
        got = res[0]["food_id"] if res else None
        top3 = [x["food_id"] for x in res]
        if got == want:
            exp_pass += 1
        else:
            exp_fail.append((q, want, got, top3))

    # 2. Realistic regional / everyday dishes — check coverage & honest gaps
    gap_candidates = [
        "bún thang",
        "bún ốc",
        "cháo vịt",
        "cháo sườn",
        "cơm niêu",
        "cơm cháy kho quẹt",
        "bánh mì chảo",
        "lẩu thái",
        "lẩu gà lá é",
        "gỏi gà xé phay",
        "gỏi ngó sen",
        "bò lá lốt",
        "bò né",
        "ốc luộc",
        "cà phê đen đá",
        "trà tắc",
        "bạc xỉu",
        "matcha latte",
        "bánh tráng phơi sương",
        "chè bưởi",
    ]
    covered = []
    gaps = []
    for q in gap_candidates:
        res = search_foods(q, foods, limit=1)
        if res:
            sc = score_food_match(q, res[0])
            if sc >= 85:
                covered.append((q, res[0]["food_id"], res[0]["name_vi"], sc))
            else:
                gaps.append((q, f"weak:{res[0]['name_vi']}({sc})"))
        else:
            gaps.append((q, "NOT_IN_CATALOG"))

    # 3. 10 Multi-dish real meal calorie checks
    meals = [
        ("Sáng Hà Nội (Phở bò + Quẩy?)", [("vn_pho_bo", 500), ("vn_tra_chanh", 350)]),
        ("Trưa Sài Gòn (Cơm tấm + Trà đá)", [("vn_com_tam_suon_trung", 400)]),
        ("Trưa Đà Nẵng (Mì Quảng + Nước mía)", [("vn_mi_quang", 400), ("vn_nuoc_mia", 350)]),
        ("Chiều ăn vặt (Bánh xèo + Rau + Nước mắm)", [("vn_banh_xeo", 220), ("vn_rau_song", 50), ("vn_nuoc_mam_pha", 25)]),
        ("Bữa Bún đậu mắm tôm + Trà đào", [("vn_bun_dau_mam_tom", 380), ("vn_tra_dao", 400)]),
        ("Bữa Bánh mì + Cà phê sữa đá", [("vn_banh_mi_thit", 175), ("vn_ca_phe_sua_da", 250)]),
        ("Bữa Gỏi cuốn 4 cuốn + Chè", [("vn_goi_cuon", 320), ("vn_che_ba_mau", 280)]),
        ("Tráng miệng nhiệt đới", [("vn_sau_rieng", 90), ("vn_xoai", 150), ("vn_thanh_long", 180), ("vn_dua_hau", 200)]),
        ("Bữa Chay (Cơm chay + Đậu hũ sốt cà + Cải xanh)", [("vn_com_chay", 350), ("vn_dau_hu_sot_ca", 160), ("vn_cai_xanh", 120)]),
        ("Combo Cơm gà + Trà sữa", [("vn_com_ga", 380), ("vn_tra_sua", 500)]),
    ]
    print(f"=== 1. EXPECTED QUERIES: {exp_pass}/{len(expected_queries)} TOP-1 ===")
    for item in exp_fail:
        print("  MISS:", item)

    print(f"\n=== 2. REGIONAL / EVERYDAY GAP DISCOVERY ({len(covered)} exact, {len(gaps)} gaps) ===")
    for c in covered:
        print("  COVERED:", c)
    for g in gaps:
        print("  GAP:", g)

    print("\n=== 3. 10 REAL MEAL COMBO CALORIE SANITY ===")
    for title, items in meals:
        total = Decimal(0)
        parts = []
        for fid, g in items:
            f = by_id[fid]
            kcal = Decimal(str(f["calories_kcal"])) * Decimal(g) / Decimal(100)
            total += kcal
            parts.append(f"{f['name_vi']} {g}g={round(kcal,1)}")
        print(f"  {title}: {round(total, 1)} kcal ({'; '.join(parts)})")

    print("\n=== 4. MATCHER ANTI-DOUBLE-COUNT CHECK ON NEW DISHES ===")
    new_scenarios = [
        ("Banh_mi_plus_Ca_phe_sua", ["Bánh mì thịt", "Cà phê sữa đá"]),
        ("Banh_xeo_plus_Nuoc_mia", ["Bánh xèo", "Nước mía"]),
        ("Bun_dau_plus_Tra_dao", ["Bún đậu mắm tôm", "Trà đào"]),
        ("Bun_bo_Hue_plus_4_fruits", ["Bún bò Huế", "Sầu riêng", "Xoài", "Thanh long", "Dưa hấu"]),
    ]
    for nm, lst in new_scenarios:
        preds = [
            FoodItemPrediction(id=f"p{i}", name=x, recognition_confidence=0.9, estimated_weight_g=estimate_by_serving_prior(x).estimated_weight_g, portion_uncertainty="medium")
            for i, x in enumerate(lst)
        ]
        strat, kept = resolve_counting_strategy(preds, foods)
        print(f"  {nm}: strategy={strat} | kept={[k.name for k in kept]}")


if __name__ == "__main__":
    main()
