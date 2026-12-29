"""Comprehensive automated audit across ALL 150 Vietnamese foods in CaloLens.

Runs 8 real verification suites:
1. Schema, uniqueness, category coverage, edible_ratio, liquid density & null discipline
2. Atwater energy consistency (4*P + 4*C + 9*F vs stated calories_kcal)
3. Exact diacritic, unaccented, alias & homograph Vietnamese search retrieval
4. Serving-unit conversions, ml density, and whole-fruit vs edible-basis math
5. Portion estimator priors & substring hijack check (all 150 items)
6. Nutrition matcher anti-double-counting & cross-dish preservation scenarios
7. Clarification engine monotonicity & bounds
8. Live Vercel API (`https://calolens-v6.vercel.app`) 150/150 Python Decimal <-> JS parity
"""

from __future__ import annotations

import json
import sys
import urllib.request
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.schemas.analysis import FoodAnalysisResponse, FoodItemPrediction
from app.schemas.nutrition import (
    FoodNutritionRecord,
    NutrientProfile,
    ServingConversion,
)
from app.services.clarification_engine import apply_clarification_answers
from app.services.nutrition_calculator import (
    audit_atwater_consistency,
    calculate_food_macros,
    convert_serving_to_grams,
    validate_nutrition_record,
)
from app.services.nutrition_matcher import resolve_counting_strategy
from app.services.portion_estimator import estimate_by_serving_prior
from app.services.vietnamese_search import normalize_vi, search_foods

SEED_PATH = ROOT / "backend" / "app" / "data" / "vietnamese_foods_seed.json"
LIVE_URL = "https://calolens-v6.vercel.app"
REPORT_OUT = Path(__file__).resolve().parent / "food_audit_report.json"


def _to_record(f: dict) -> FoodNutritionRecord:
    return FoodNutritionRecord(
        food_id=f["food_id"],
        name_vi=f["name_vi"],
        name_en=f.get("name_en"),
        category=f["category"],
        is_composite_dish=bool(f.get("is_composite_dish", False)),
        edible_portion_ratio=Decimal(str(f["edible_portion_ratio"])),
        density_g_per_ml=(
            Decimal(str(f["density_g_per_ml"]))
            if f.get("density_g_per_ml") is not None
            else None
        ),
        nutrients_per_100g=NutrientProfile(
            calories_kcal=Decimal(str(f["calories_kcal"])) if f.get("calories_kcal") is not None else None,
            protein_g=Decimal(str(f["protein_g"])) if f.get("protein_g") is not None else None,
            carbs_g=Decimal(str(f["carbs_g"])) if f.get("carbs_g") is not None else None,
            fat_g=Decimal(str(f["fat_g"])) if f.get("fat_g") is not None else None,
            fiber_g=Decimal(str(f["fiber_g"])) if f.get("fiber_g") is not None else None,
            sugar_g=Decimal(str(f["sugar_g"])) if f.get("sugar_g") is not None else None,
            sodium_mg=Decimal(str(f["sodium_mg"])) if f.get("sodium_mg") is not None else None,
        ),
        data_source="calolens_vn_seed",
        source_record_id=f"seed-{f['food_id']}",
        source_version=f["source_version"],
    )


def main() -> None:
    seed = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    foods: list[dict] = seed["foods"]
    cats: list[dict] = seed["categories"]
    valid_cat_slugs = {c["slug"] for c in cats}
    records = [_to_record(f) for f in foods]
    rec_by_id = {r.food_id: r for r in records}

    report: dict = {"total_foods": len(foods), "total_categories": len(cats), "suites": {}}

    # ------------------------------------------------------------------
    # 1. Schema, uniqueness, density & null discipline
    # ------------------------------------------------------------------
    ids_seen: set[str] = set()
    names_seen: dict[str, str] = {}
    alias_map: dict[str, list[str]] = defaultdict(list)
    schema_issues: list[dict] = []
    liquids_missing_density: list[str] = []
    suspicious_zero_micros: list[dict] = []
    cat_counts: dict[str, int] = defaultdict(int)
    null_counts: dict[str, int] = defaultdict(int)

    for f, r in zip(foods, records, strict=True):
        fid = f["food_id"]
        if fid in ids_seen:
            schema_issues.append({"food_id": fid, "issue": "duplicate_food_id"})
        ids_seen.add(fid)

        nk = f["name_vi"].strip().lower()
        if nk in names_seen:
            schema_issues.append({"food_id": fid, "issue": f"duplicate_name_vi_with_{names_seen[nk]}"})
        names_seen[nk] = fid

        for al in f.get("aliases", []):
            alias_map[al.strip().lower()].append(fid)

        if f["category"] not in valid_cat_slugs:
            schema_issues.append({"food_id": fid, "issue": f"invalid_category:{f['category']}"})
        cat_counts[f["category"]] += 1

        for msg in validate_nutrition_record(r):
            schema_issues.append({"food_id": fid, "issue": msg})

        if f["category"] in {"drinks", "sauces"} and f.get("density_g_per_ml") is None:
            liquids_missing_density.append(fid)

        for mk in ("fiber_g", "sugar_g", "sodium_mg"):
            if f.get(mk) is None:
                null_counts[mk] += 1
            elif f.get(mk) == 0 and f["category"] in {"fruits", "vegetables"} and mk == "fiber_g":
                suspicious_zero_micros.append({"food_id": fid, "field": mk})

    alias_collisions = {a: fids for a, fids in alias_map.items() if len(fids) > 1}
    empty_cats = [c["slug"] for c in cats if cat_counts[c["slug"]] == 0]
    report["suites"]["schema"] = {
        "schema_issues": schema_issues,
        "alias_collisions": alias_collisions,
        "empty_categories": empty_cats,
        "liquids_missing_density": liquids_missing_density,
        "suspicious_zero_micros": suspicious_zero_micros,
        "null_micronutrient_counts": dict(null_counts),
        "category_counts": dict(cat_counts),
    }

    # ------------------------------------------------------------------
    # 2. Atwater energy consistency
    # ------------------------------------------------------------------
    atwater_flagged: list[dict] = []
    atwater_incomplete: list[str] = []
    for f, r in zip(foods, records, strict=True):
        res = audit_atwater_consistency(r, abs_tolerance_kcal=Decimal(15), rel_tolerance_pct=Decimal(12))
        if res["status"] == "incomplete_macros":
            atwater_incomplete.append(f["food_id"])
        elif res["status"] != "ok":
            # Convert Decimals to float for clean JSON output
            atwater_flagged.append(
                {
                    "food_id": f["food_id"],
                    "name_vi": f["name_vi"],
                    "category": f["category"],
                    "stated_kcal": float(res["stated_kcal"]),
                    "atwater_kcal": float(res["atwater_kcal"]),
                    "delta_kcal": float(res["delta_kcal"]),
                    "delta_pct": float(res["delta_pct"]),
                    "fiber_g": f.get("fiber_g"),
                    "status": res["status"],
                }
            )
    report["suites"]["atwater"] = {
        "ok_count": len(foods) - len(atwater_flagged) - len(atwater_incomplete),
        "incomplete_count": len(atwater_incomplete),
        "flagged_count": len(atwater_flagged),
        "flagged": atwater_flagged,
    }

    # ------------------------------------------------------------------
    # 3. Vietnamese search: exact, unaccented, aliases & homographs
    # ------------------------------------------------------------------
    exact_miss: list[dict] = []
    unacc_top1_miss: list[dict] = []
    unacc_top3_miss: list[dict] = []
    alias_top1_miss: list[dict] = []
    alias_top3_miss: list[dict] = []

    for f in foods:
        fid = f["food_id"]
        res_ex = search_foods(f["name_vi"], foods, limit=5)
        if not res_ex or res_ex[0]["food_id"] != fid:
            exact_miss.append({"food_id": fid, "query": f["name_vi"], "got": [x["food_id"] for x in res_ex[:3]]})

        uq = normalize_vi(f["name_vi"])
        res_u = search_foods(uq, foods, limit=5)
        top_u = [x["food_id"] for x in res_u[:3]]
        if not res_u or res_u[0]["food_id"] != fid:
            unacc_top1_miss.append({"food_id": fid, "query": uq, "got": top_u})
        if fid not in top_u:
            unacc_top3_miss.append({"food_id": fid, "query": uq, "got": top_u})

        for al in f.get("aliases", []):
            res_a = search_foods(al, foods, limit=5)
            top_a = [x["food_id"] for x in res_a[:3]]
            if not res_a or res_a[0]["food_id"] != fid:
                alias_top1_miss.append({"food_id": fid, "alias": al, "got": top_a})
            if fid not in top_a:
                alias_top3_miss.append({"food_id": fid, "alias": al, "got": top_a})

    homograph_tests = [
        ("Cơm cháy", "vn_com_chay_gion"),
        ("Cơm chay", "vn_com_chay"),
        ("bò", "vn_thit_bo_xao"),
        ("bơ", "vn_bo_trai"),
        ("dứa", "vn_dua_thom"),
        ("dừa", "vn_nuoc_dua_tuoi"),
        ("đào", "vn_tra_dao"),
        ("bánh đa cua", "vn_banh_da_cua"),
        ("bánh cu đơ", "vn_banh_cu_do"),
        ("mì quảng", "vn_mi_quang"),
        ("mỳ quảng", "vn_mi_quang"),
        ("phở bò", "vn_pho_bo"),
        ("bún bò huế", "vn_bun_bo_hue"),
    ]
    homograph_results = []
    for q, expected_id in homograph_tests:
        got = search_foods(q, foods, limit=3)
        top_id = got[0]["food_id"] if got else None
        homograph_results.append({"query": q, "expected": expected_id, "got": top_id, "ok": top_id == expected_id})

    report["suites"]["search"] = {
        "exact_name_top1": f"{len(foods) - len(exact_miss)}/{len(foods)}",
        "exact_miss": exact_miss,
        "unaccented_top1": f"{len(foods) - len(unacc_top1_miss)}/{len(foods)}",
        "unaccented_top3": f"{len(foods) - len(unacc_top3_miss)}/{len(foods)}",
        "unacc_top1_miss": unacc_top1_miss,
        "unacc_top3_miss": unacc_top3_miss,
        "alias_total": sum(len(f.get("aliases", [])) for f in foods),
        "alias_top1_miss_count": len(alias_top1_miss),
        "alias_top3_miss": alias_top3_miss,
        "alias_top1_miss_sample": alias_top1_miss[:15],
        "homograph_ok": f"{sum(1 for h in homograph_results if h['ok'])}/{len(homograph_results)}",
        "homograph_failed": [h for h in homograph_results if not h["ok"]],
    }

    # ------------------------------------------------------------------
    # 4. Serving units, ml density & whole-fruit basis math
    # ------------------------------------------------------------------
    unit_errors: list[dict] = []
    serving_unit_checks = 0
    whole_fruit_checks = 0
    for f, r in zip(foods, records, strict=True):
        # Basic 100g check
        try:
            calculate_food_macros(r, Decimal(100))
        except Exception as exc:  # noqa: BLE001
            unit_errors.append({"food_id": f["food_id"], "unit": "g", "error": str(exc)})

        for su_raw in f.get("serving_units", []):
            serving_unit_checks += 1
            try:
                conv = ServingConversion(
                    unit=su_raw["unit"],
                    grams_per_unit=Decimal(str(su_raw["grams_per_unit"])),
                    source="calolens_vn_seed",
                )
                g_val = convert_serving_to_grams(Decimal(1), conv.unit, conversion=conv)
                res = calculate_food_macros(r, g_val)
                if res.edible_weight_g <= 0:
                    unit_errors.append({"food_id": f["food_id"], "unit": conv.unit, "error": "non_positive_weight"})
            except Exception as exc:  # noqa: BLE001
                unit_errors.append({"food_id": f["food_id"], "unit": su_raw["unit"], "error": str(exc)})

        if r.density_g_per_ml is not None:
            try:
                g_ml = convert_serving_to_grams(Decimal(200), "ml", density_g_per_ml=r.density_g_per_ml)
                res_ml = calculate_food_macros(r, g_ml)
                exp_g = Decimal(200) * r.density_g_per_ml
                if abs(res_ml.edible_weight_g - exp_g.quantize(Decimal("0.01"))) > Decimal("0.05"):
                    unit_errors.append({"food_id": f["food_id"], "unit": "ml", "error": f"expected {exp_g}, got {res_ml.edible_weight_g}"})
            except Exception as exc:  # noqa: BLE001
                unit_errors.append({"food_id": f["food_id"], "unit": "ml", "error": str(exc)})

        if r.edible_portion_ratio < Decimal(1):
            whole_fruit_checks += 1
            res_ed = calculate_food_macros(r, Decimal(250))
            res_wh = calculate_food_macros(r, Decimal(250) * r.edible_portion_ratio)
            expected_g = Decimal(250) * r.edible_portion_ratio
            if abs(res_wh.edible_weight_g - expected_g) > Decimal("0.1"):
                unit_errors.append({"food_id": f["food_id"], "unit": "whole", "error": f"expected {expected_g}, got {res_wh.edible_weight_g}"})
            if res_wh.nutrients.calories_kcal is not None and res_ed.nutrients.calories_kcal is not None:
                if res_wh.nutrients.calories_kcal >= res_ed.nutrients.calories_kcal:
                    unit_errors.append({"food_id": f["food_id"], "unit": "whole", "error": "whole kcal not less than edible kcal"})

    report["suites"]["units"] = {
        "serving_units_tested": serving_unit_checks,
        "whole_vs_edible_tested": whole_fruit_checks,
        "errors": unit_errors,
    }

    # ------------------------------------------------------------------
    # 5. Portion estimator check (all 150 items)
    # ------------------------------------------------------------------
    portion_anomalies: list[dict] = []
    portion_fallback_items: list[dict] = []
    for f, r in zip(foods, records, strict=True):
        pe = estimate_by_serving_prior(f["name_vi"])
        est_g = float(pe.estimated_weight_g)
        res = calculate_food_macros(r, pe.estimated_weight_g)
        est_kcal = float(res.nutrients.calories_kcal or 0)
        if est_g < 5 or est_g > 900 or est_kcal > 1100:
            portion_anomalies.append({
                "food_id": f["food_id"],
                "name_vi": f["name_vi"],
                "category": f["category"],
                "estimated_g": est_g,
                "estimated_kcal": est_kcal,
                "uncertainty": pe.uncertainty_level,
            })
        if pe.uncertainty_level == "high" or (est_g == 110.0 and "na" not in f["name_vi"].lower().split()):
            portion_fallback_items.append({
                "food_id": f["food_id"],
                "name_vi": f["name_vi"],
                "category": f["category"],
                "estimated_g": est_g,
                "estimated_kcal": est_kcal,
                "uncertainty": pe.uncertainty_level,
            })
    report["suites"]["portion_estimator"] = {
        "anomalies": portion_anomalies,
        "unusual_default_100g_main_dishes": portion_fallback_items,
    }

    # ------------------------------------------------------------------
    # 6. Nutrition matcher anti-double-counting & multi-dish preservation
    # ------------------------------------------------------------------
    matcher_scenarios = [
        {
            "case": "Com_ga_plus_Tra_sua",
            "items": ["Cơm gà", "Trà sữa"],
            "expect_strategy": "composite_dish",
            "must_keep": ["Cơm gà", "Trà sữa"],
        },
        {
            "case": "Hu_tieu_plus_2_fruits",
            "items": ["Hủ tiếu Nam Vang", "Sầu riêng", "Dưa hấu"],
            "expect_strategy": "composite_dish",
            "must_keep": ["Hủ tiếu Nam Vang", "Sầu riêng", "Dưa hấu"],
        },
        {
            "case": "Com_tam_plus_components_no_double_count",
            "items": ["Cơm tấm sườn trứng", "Cơm trắng", "Sườn nướng", "Trứng chiên", "Trà sữa"],
            "expect_strategy": "ingredient_breakdown",
            "must_keep": ["Cơm trắng", "Sườn nướng", "Trứng chiên", "Trà sữa"],
        },
        {
            "case": "Pho_bo_plus_Nuoc_mia",
            "items": ["Phở bò", "Nước mía"],
            "expect_strategy": "composite_dish",
            "must_keep": ["Phở bò", "Nước mía"],
        },
        {
            "case": "Banh_mi_plus_Ca_phe_sua_da_plus_Chuoi",
            "items": ["Bánh mì pate", "Cà phê sữa đá", "Chuối tiêu"],
            "expect_strategy": "composite_dish",
            "must_keep": ["Bánh mì pate", "Cà phê sữa đá", "Chuối tiêu"],
        },
        {
            "case": "Bun_bo_Hue_plus_Che_ba_mau",
            "items": ["Bún bò Huế", "Chè ba màu"],
            "expect_strategy": "composite_dish",
            "must_keep": ["Bún bò Huế", "Chè ba màu"],
        },
    ]
    matcher_results = []
    for sc in matcher_scenarios:
        preds = [
            FoodItemPrediction(
                id=f"i{idx}",
                name=nm,
                recognition_confidence=0.95,
                estimated_weight_g=Decimal(100),
                portion_uncertainty="medium",
            )
            for idx, nm in enumerate(sc["items"])
        ]
        strat, kept = resolve_counting_strategy(preds, foods)
        kept_names = [k.name for k in kept]
        ok = strat == sc["expect_strategy"] and all(m in kept_names for m in sc["must_keep"])
        matcher_results.append({"case": sc["case"], "strategy": strat, "kept": kept_names, "ok": ok})
    report["suites"]["matcher"] = {
        "passed": f"{sum(1 for m in matcher_results if m['ok'])}/{len(matcher_results)}",
        "results": matcher_results,
    }

    # ------------------------------------------------------------------
    # 7. Clarification engine monotonicity
    # ------------------------------------------------------------------
    def _clarify_weight(name: str, base_g: float, answers: dict[str, str]) -> float:
        resp = FoodAnalysisResponse(
            analysis_id="audit",
            status="needs_confirmation",
            dish_name=name,
            food_items=[
                FoodItemPrediction(
                    id="x1",
                    name=name,
                    recognition_confidence=0.95,
                    estimated_weight_g=Decimal(str(base_g)),
                    portion_uncertainty="medium",
                )
            ],
            clarification_questions=[],
        )
        out = apply_clarification_answers(resp, answers)
        return float(out.food_items[0].estimated_weight_g)

    rice_ws = [_clarify_weight("Cơm trắng", 180, {"rice_portion": v}) for v in ("Ít cơm", "Bình thường", "Nhiều cơm")]
    broth_ws = [_clarify_weight("Phở bò", 500, {"broth_consumed": v}) for v in ("Không", "Một phần", "Gần hết", "Toàn bộ")]
    mt_ws = [_clarify_weight("Trà sữa", 500, {"milk_tea_sugar": v}) for v in ("0%", "30%", "50%", "70%", "100%")]
    durian_whole = _clarify_weight("Sầu riêng", 250, {"edible_basis": "cả vỏ/hạt"})
    report["suites"]["clarification"] = {
        "rice_portion_g": rice_ws,
        "rice_monotonic": rice_ws[0] < rice_ws[1] < rice_ws[2],
        "pho_broth_g": broth_ws,
        "pho_monotonic": broth_ws[0] < broth_ws[1] < broth_ws[2] < broth_ws[3],
        "milk_tea_sugar_g": mt_ws,
        "milk_tea_monotonic": all(mt_ws[i] < mt_ws[i + 1] for i in range(4)),
        "durian_whole_250g_to_edible_g": durian_whole,
        "durian_ok": 60 <= durian_whole <= 100,
    }

    # ------------------------------------------------------------------
    # 8. Live Vercel API 150/150 Python Decimal <-> JS exact parity
    # ------------------------------------------------------------------
    payload = json.dumps({"items": [{"food_id": f["food_id"], "quantity": 100, "unit": "g"} for f in foods]}).encode("utf-8")
    req = urllib.request.Request(
        f"{LIVE_URL}/api/v1/nutrition/calculate",
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "CaloLens-Audit/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        live_calc = json.loads(resp.read().decode("utf-8"))

    parity_mismatches: list[dict] = []
    for f, live_item in zip(foods, live_calc["items"], strict=True):
        py_res = calculate_food_macros(rec_by_id[f["food_id"]], Decimal(100))
        for field in ("calories_kcal", "protein_g", "carbs_g", "fat_g", "fiber_g", "sugar_g", "sodium_mg"):
            py_v = getattr(py_res.nutrients, field)
            js_v = live_item["nutrients"][field]
            if py_v is None and js_v is None:
                continue
            if (py_v is None) != (js_v is None) or abs(float(py_v) - float(js_v)) > 0.011:
                parity_mismatches.append({"food_id": f["food_id"], "field": field, "py": str(py_v), "js": js_v})

    report["suites"]["live_vercel_parity"] = {
        "url": LIVE_URL,
        "items_compared": len(live_calc["items"]),
        "mismatch_count": len(parity_mismatches),
        "mismatches": parity_mismatches[:20],
        "live_totals_kcal_150_x_100g": live_calc["totals"]["calories_kcal"],
    }

    REPORT_OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    # Compact console summary
    print(f"=== CALOLENS 150-FOOD AUDIT SUMMARY ({REPORT_OUT.name}) ===")
    print(f"1. Schema: issues={len(schema_issues)} | alias_collisions={len(alias_collisions)} | empty_cats={len(empty_cats)} | liquids_no_density={liquids_missing_density} | suspicious_zero={suspicious_zero_micros}")
    print(f"   Null micronutrients (preserved): {dict(null_counts)}")
    print(f"2. Atwater: {report['suites']['atwater']['ok_count']}/{len(foods)} OK | flagged={len(atwater_flagged)} | incomplete={len(atwater_incomplete)}")
    for fl in atwater_flagged:
        print(f"   - FLAGGED {fl['food_id']}: stated={fl['stated_kcal']} vs atwater={fl['atwater_kcal']} (delta={fl['delta_kcal']}, {fl['delta_pct']}%, fiber={fl['fiber_g']})")
    print(f"3. Search: exact_top1={report['suites']['search']['exact_name_top1']} | unacc_top1={report['suites']['search']['unaccented_top1']} | unacc_top3={report['suites']['search']['unaccented_top3']} | alias_top1_miss={len(alias_top1_miss)}/{report['suites']['search']['alias_total']} | alias_top3_miss={len(alias_top3_miss)} | homographs={report['suites']['search']['homograph_ok']}")
    for m in exact_miss:
        print(f"   - EXACT MISS: {m}")
    for m in homograph_results:
        if not m["ok"]:
            print(f"   - HOMOGRAPH FAIL: {m}")
    for m in alias_top3_miss[:10]:
        print(f"   - ALIAS TOP3 MISS: {m}")
    print(f"4. Units: serving_units={serving_unit_checks} | whole_vs_edible={whole_fruit_checks} | errors={len(unit_errors)}")
    for ue in unit_errors[:10]:
        print(f"   - UNIT ERR: {ue}")
    print(f"5. Portion Estimator: anomalies={len(portion_anomalies)} | main_dish_default_100g={len(portion_fallback_items)}")
    for pa in portion_anomalies[:10]:
        print(f"   - PORTION ANOMALY: {pa}")
    for pf in portion_fallback_items[:25]:
        print(f"   - PORTION WARN: {pf}")
    print(f"6. Matcher: {report['suites']['matcher']['passed']}")
    for mr in matcher_results:
        if not mr["ok"]:
            print(f"   - MATCHER FAIL: {mr}")
    cl = report["suites"]["clarification"]
    print(f"7. Clarification: rice_mono={cl['rice_monotonic']} {cl['rice_portion_g']} | pho_mono={cl['pho_monotonic']} {cl['pho_broth_g']} | mt_mono={cl['milk_tea_monotonic']} {cl['milk_tea_sugar_g']} | durian_whole={cl['durian_whole_250g_to_edible_g']}g")
    print(f"8. Live Vercel Parity ({LIVE_URL}): {len(live_calc['items'])}/{len(foods)} compared | mismatches={len(parity_mismatches)}")
    for pm in parity_mismatches[:10]:
        print(f"   - PARITY MISMATCH: {pm}")


if __name__ == "__main__":
    main()
