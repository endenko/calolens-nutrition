"""Run end-to-end deterministic nutrition & pixel QC demo on Vietnamese meal sample images.

IMPORTANT HONESTY NOTE:
- Image quality checks (dimensions, luminance, overexposure, sharpness) and JPEG preprocessing
  run on the REAL image files in `datasets/demo_samples/`.
- Live VLM recognition is NOT called when GEMINI_API_KEY / OPENAI_API_KEY are absent; the script
  explicitly verifies that `UnconfiguredFoodRecognitionProvider` fails closed (HTTP 503).
- Ingredient lists below are deterministic visual evaluation fixtures matching the actual items
  visible in each generated sample image, passed through the REAL `NutritionMatcher`,
  `compare_composite_vs_components`, `nutrition_calculator`, and `ClarificationEngine`.
"""

from __future__ import annotations

import asyncio
import json
import sys
from decimal import Decimal
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.errors import AppError  # noqa: E402
from app.schemas.analysis import FoodAnalysisResponse, FoodItemPrediction  # noqa: E402
from app.services.ai_provider import ImagePayload  # noqa: E402
from app.services.vlm_providers import UnconfiguredFoodRecognitionProvider  # noqa: E402
from app.services.clarification_engine import (  # noqa: E402
    RuleBasedClarificationEngine,
    apply_clarification_answers,
)
from app.services.image_quality import inspect_image_quality, preprocess_meal_image  # noqa: E402
from app.services.nutrition_matcher import (  # noqa: E402
    compare_composite_vs_components,
    enrich_analysis_with_nutrition,
    resolve_counting_strategy,
)

DEMO_DIR = ROOT / "datasets" / "demo_samples"
SEED_PATH = BACKEND_DIR / "app" / "data" / "vietnamese_foods_seed.json"

FIXTURE_SCENARIOS: list[dict[str, Any]] = [
    {
        "image_file": "mi_quang.jpg",
        "dish_title": "Mì Quảng tôm thịt",
        "composite_food_id": "vn_mi_quang",
        "composite_weight_g": Decimal("400"),
        "components": [
            (
                "vn_soi_mi_quang",
                "Sợi mì Quảng",
                Decimal("180"),
                Decimal("150"),
                Decimal("210"),
            ),
            ("vn_thit_heo_luoc", "Thịt heo luộc", Decimal("60"), Decimal("45"), Decimal("75")),
            ("vn_tom_luoc", "Tôm luộc", Decimal("30"), Decimal("22"), Decimal("38")),
            ("vn_trung_luoc", "Trứng cút luộc", Decimal("10"), Decimal("8"), Decimal("12")),
            ("vn_dau_phong_rang", "Đậu phộng rang", Decimal("15"), Decimal("10"), Decimal("20")),
            (
                "vn_banh_trang_nuong",
                "Bánh tráng nướng",
                Decimal("20"),
                Decimal("15"),
                Decimal("25"),
            ),
            (
                "vn_nuoc_dung_mi_quang",
                "Nước dùng mì Quảng",
                Decimal("90"),
                Decimal("60"),
                Decimal("120"),
            ),
            ("vn_rau_song", "Rau sống trộn", Decimal("40"), Decimal("30"), Decimal("50")),
        ],
        "clarification_answers": {"broth_consumed": "Không"},
        "extra_independent": [],
    },
    {
        "image_file": "com_tam_suon_trung.jpg",
        "dish_title": "Cơm tấm sườn trứng",
        "composite_food_id": "vn_com_tam_suon_trung",
        "composite_weight_g": Decimal("400"),
        "components": [
            ("vn_com_trang", "Cơm trắng", Decimal("180"), Decimal("150"), Decimal("210")),
            ("vn_suon_nuong", "Sườn nướng", Decimal("120"), Decimal("100"), Decimal("145")),
            ("vn_trung_chien", "Trứng chiên", Decimal("50"), Decimal("45"), Decimal("60")),
            ("vn_dua_leo", "Dưa leo", Decimal("30"), Decimal("20"), Decimal("40")),
            ("vn_ca_chua", "Cà chua", Decimal("30"), Decimal("20"), Decimal("40")),
            ("vn_mo_hanh", "Mỡ hành", Decimal("10"), Decimal("5"), Decimal("15")),
            ("vn_nuoc_mam_pha", "Nước mắm pha", Decimal("20"), Decimal("10"), Decimal("30")),
        ],
        "clarification_answers": {"rice_portion": "Ít cơm", "fish_sauce_used": "Một phần"},
        "extra_independent": [],
    },
    {
        "image_file": "pho_bo.jpg",
        "dish_title": "Phở bò tái chín",
        "composite_food_id": "vn_pho_bo",
        "composite_weight_g": Decimal("500"),
        "components": [
            ("vn_banh_pho", "Bánh phở tươi", Decimal("180"), Decimal("150"), Decimal("210")),
            ("vn_thit_bo_xao", "Thịt bò", Decimal("80"), Decimal("65"), Decimal("100")),
            (
                "vn_nuoc_dung_pho",
                "Nước dùng phở bò",
                Decimal("250"),
                Decimal("180"),
                Decimal("320"),
            ),
            ("vn_rau_song", "Rau sống trộn", Decimal("40"), Decimal("25"), Decimal("55")),
        ],
        "clarification_answers": {"broth_consumed": "Không"},
        "extra_independent": [],
    },
    {
        "image_file": "com_ga_tra_sua.jpg",
        "dish_title": "Cơm gà + Trà sữa trân châu",
        "composite_food_id": "vn_com_ga",
        "composite_weight_g": Decimal("380"),
        "components": [
            (
                "vn_com_ga_vang",
                "Cơm nấu nước luộc gà",
                Decimal("180"),
                Decimal("150"),
                Decimal("210"),
            ),
            ("vn_ga_nuong", "Gà nướng", Decimal("150"), Decimal("125"), Decimal("175")),
            ("vn_dua_leo", "Dưa leo", Decimal("35"), Decimal("25"), Decimal("45")),
            ("vn_rau_song", "Rau sống trộn", Decimal("20"), Decimal("15"), Decimal("30")),
            ("vn_nuoc_mam_pha", "Nước mắm pha", Decimal("20"), Decimal("10"), Decimal("30")),
        ],
        "clarification_answers": {"cup_volume_ml": "500 ml", "milk_tea_sugar": "50%"},
        "extra_independent": [
            ("vn_tra_sua", "Trà sữa", Decimal("520"), Decimal("450"), Decimal("580")),
        ],
    },
]


def _load_catalog() -> list[dict[str, Any]]:
    data = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    return list(data["foods"])


def _check_vlm_fail_closed(raw_bytes: bytes) -> str:
    provider = UnconfiguredFoodRecognitionProvider()
    try:
        asyncio.run(
            provider.analyze_image(
                ImagePayload(content=raw_bytes, content_type="image/jpeg")
            )
        )
        return "UNEXPECTED_SUCCESS"
    except AppError as exc:
        return f"HTTP {exc.status_code} {exc.code}: {exc.message}"


def main() -> None:
    catalog = _load_catalog()
    clarifier = RuleBasedClarificationEngine()
    print("=" * 80)
    print("CALOLENS — DETERMINISTIC MULTI-DISH DISCREPANCY & IMAGE QC DEMO")
    print("=" * 80)
    print(f"Seed catalog loaded: {len(catalog)} foods ({SEED_PATH.name})")

    first_img = (DEMO_DIR / FIXTURE_SCENARIOS[0]["image_file"]).read_bytes()
    print(f"Live VLM fail-closed check: {_check_vlm_fail_closed(first_img)}")
    print("Note: Ingredient breakdowns below are visual evaluation fixtures (NO live VLM call).")
    print()

    for idx, scenario in enumerate(FIXTURE_SCENARIOS, start=1):
        img_path = DEMO_DIR / scenario["image_file"]
        raw = img_path.read_bytes()
        qc = inspect_image_quality(raw)
        preprocessed = preprocess_meal_image(raw, max_side_px=1280, jpeg_quality=85)

        print(f"--- [{idx}] {scenario['dish_title']} ({scenario['image_file']}) ---")
        print(
            f"  QC status={qc.status} | {qc.width_px}x{qc.height_px} | "
            f"brightness={qc.mean_brightness}/255 | overexp={qc.overexposed_ratio} | "
            f"sharpness={qc.sharpness_score} | "
            f"size={len(raw) // 1024} KB -> {len(preprocessed) // 1024} KB"
        )
        if qc.warnings:
            print(f"  QC warnings: {qc.warnings}")

        comp_specs = [(fid, w) for fid, _n, w, _lo, _hi in scenario["components"]]
        cmp = compare_composite_vs_components(
            scenario["composite_food_id"],
            scenario["composite_weight_g"],
            comp_specs,
            catalog,
        )
        print(
            f"  Composite ({cmp['composite_name']} {cmp['composite_weight_g']}g): "
            f"{cmp['composite_kcal']} kcal"
        )
        print(f"  Components sum ({sum(w for _, w in comp_specs)}g): {cmp['components_kcal']} kcal")
        print(
            f"  Discrepancy (Components - Composite): "
            f"{cmp['delta_kcal']} kcal ({cmp['delta_pct']}%)"
        )
        for row in cmp["components"]:
            print(
                f"    - {row['name_vi']} ({row['weight_g']}g): "
                f"{row['calories_kcal']} kcal [src={row['source_record_id']}]"
            )

        # Verify NutritionMatcher anti-double-counting (composite + components + optional drink)
        pred_items = [
            FoodItemPrediction(
                id="composite_main",
                name=cmp["composite_name"],
                estimated_weight_g=scenario["composite_weight_g"],
            )
        ]
        for j, (_fid, label, w, lo, hi) in enumerate(scenario["components"], start=1):
            pred_items.append(
                FoodItemPrediction(
                    id=f"c{j}",
                    name=label,
                    estimated_weight_g=w,
                    weight_range_g=(lo, hi),
                    portion_uncertainty="medium",
                )
            )
        for k, (_fid, label, w, lo, hi) in enumerate(scenario["extra_independent"], start=1):
            pred_items.append(
                FoodItemPrediction(
                    id=f"ind{k}",
                    name=label,
                    estimated_weight_g=w,
                    weight_range_g=(lo, hi),
                    portion_uncertainty="medium",
                )
            )

        strategy, kept = resolve_counting_strategy(pred_items, catalog)
        kept_names = [i.name for i in kept]
        print(f"  Counting strategy: {strategy} | kept ({len(kept)}): {', '.join(kept_names)}")

        base_analysis = enrich_analysis_with_nutrition(
            FoodAnalysisResponse(
                analysis_id=f"demo_{idx}",
                status="needs_confirmation",
                dish_name=scenario["dish_title"],
                food_items=pred_items,
            ),
            catalog,
        )
        questions = clarifier.generate_questions(base_analysis)
        if base_analysis.estimated_range_kcal:
            lo_k, hi_k = base_analysis.estimated_range_kcal
            print(
                f"  Before clarification: {base_analysis.estimated_total_kcal} kcal "
                f"(range {lo_k}–{hi_k} kcal)"
            )
        else:
            print(f"  Before clarification: {base_analysis.estimated_total_kcal} kcal")
        print(f"  Clarification Qs ({len(questions)}): {[q.field for q in questions]}")

        if scenario["clarification_answers"]:
            adj_raw = apply_clarification_answers(base_analysis, scenario["clarification_answers"])
            adj = enrich_analysis_with_nutrition(adj_raw, catalog)
            rng_txt = (
                f"{adj.estimated_range_kcal[0]}–{adj.estimated_range_kcal[1]} kcal"
                if adj.estimated_range_kcal
                else "n/a"
            )
            print(
                f"  After answers {scenario['clarification_answers']}: "
                f"{adj.estimated_total_kcal} kcal (range {rng_txt})"
            )
        print()

    # Extra comparison: yellow chicken rice vs plain white rice in Cơm gà
    yellow_vs_white = compare_composite_vs_components(
        "vn_com_ga",
        Decimal("380"),
        [
            ("vn_com_trang", Decimal("180")),
            ("vn_ga_nuong", Decimal("150")),
            ("vn_dua_leo", Decimal("35")),
            ("vn_rau_song", Decimal("20")),
            ("vn_nuoc_mam_pha", Decimal("20")),
        ],
        catalog,
    )
    print("--- Bonus Sensitivity Check: Cơm gà (Cơm trắng vs Cơm vàng nấu nước gà) ---")
    print(
        f"  If misclassified as plain white rice (180g): {yellow_vs_white['components_kcal']} kcal"
    )
    print(
        f"  Delta vs vn_com_ga composite (380g): "
        f"{yellow_vs_white['delta_kcal']} kcal ({yellow_vs_white['delta_pct']}%)"
    )


if __name__ == "__main__":
    main()
