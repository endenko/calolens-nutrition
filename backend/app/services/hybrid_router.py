"""Hybrid multi-model food analysis fusion router for CaloLens.

Combines complementary AI model families behind a deterministic, testable fusion layer:
1. Vietnamese closed-set specialist (`VietTung04/vit-l-16-food-classifier`, 38 classes)
2. International Food-101 fallback (`nateraw/food`, 101 classes)
3. Open-vocabulary multi-object detector (`IDEA-Research/grounding-dino-tiny`, bounding boxes)
4. Generative multimodal VLM (`SmolVLM2-500M-FoodExtract` / `Gemini` / `OpenAI`)

Solves the exact real-world failure mode discovered in Session 010:
- Closed-set ViT confidently misclassified `Cơm gà + Trà sữa` as `Xôi xéo (93.3%)` and
  completely missed the `Trà sữa` cup.
- The Hybrid Router cross-checks detector boxes & VLM outputs against the specialist's label,
  preserves independent drinks/fruits, surfaces honest OOD conflict warnings, and never
  fabricates calories (all nutrition comes deterministically from the catalog).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.schemas.analysis import FoodAnalysisResponse, FoodItemPrediction
from app.services.hf_provider import map_hf_label_to_catalog
from app.services.portion_estimator import estimate_by_serving_prior

LOW_CONF_OOD_THRESHOLD = 0.55

# Scoped Grounding DINO prompt profiles (avoids noisy 26-class cross-talk).
DINO_PROMPT_PROFILES: dict[str, str] = {
    "viet_meal": (
        "rice. noodles. grilled pork. boiled pork. chicken. beef. shrimp. "
        "fried egg. boiled egg. herbs. cucumber. sauce bowl. milk tea cup. coffee glass."
    ),
    "street_food": (
        "baguette sandwich. spring roll. crispy crepe. fried tofu. herbs. sauce bowl. coffee glass."
    ),
    "produce_fruits": "durian. mango. dragon fruit. watermelon. orange. banana. apple.",
}

# English detector/VLM label -> (display_name_vi, food_id, is_independent_drink_or_fruit)
ENGLISH_OBJECT_TO_VN: dict[str, tuple[str, str, bool]] = {
    "milk tea cup": ("Trà sữa", "vn_tra_sua", True),
    "milk tea": ("Trà sữa", "vn_tra_sua", True),
    "bubble tea": ("Trà sữa", "vn_tra_sua", True),
    "boba": ("Trà sữa", "vn_tra_sua", True),
    "coffee glass": ("Cà phê sữa đá", "vn_ca_phe_sua_da", True),
    "iced coffee": ("Cà phê sữa đá", "vn_ca_phe_sua_da", True),
    "black coffee": ("Cà phê đen đá", "vn_ca_phe_den_da", True),
    "smoothie": ("Sinh tố bơ", "vn_sinh_to_bo", True),
    "watermelon": ("Dưa hấu", "vn_dua_hau", True),
    "durian": ("Sầu riêng", "vn_sau_rieng", True),
    "mango": ("Xoài chín", "vn_xoai", True),
    "dragon fruit": ("Thanh long", "vn_thanh_long", True),
    "rice": ("Cơm trắng", "vn_com_trang", False),
    "white rice": ("Cơm trắng", "vn_com_trang", False),
    "yellow rice": ("Cơm nấu nước luộc gà", "vn_com_ga_vang", False),
    "chicken": ("Gà luộc", "vn_ga_luoc", False),
    "grilled chicken": ("Gà nướng", "vn_ga_nuong", False),
    "fried chicken": ("Gà rán", "vn_ga_ran", False),
    "pork": ("Thịt heo luộc", "vn_thit_heo_luoc", False),
    "pork chop": ("Sườn nướng", "vn_suon_nuong", False),
    "beef": ("Thịt bò", "vn_thit_bo_xao", False),
    "shrimp": ("Tôm luộc", "vn_tom_luoc", False),
    "fried egg": ("Trứng chiên", "vn_trung_chien", False),
    "boiled egg": ("Trứng luộc / trứng cút luộc", "vn_trung_luoc", False),
    "egg": ("Trứng chiên", "vn_trung_chien", False),
    "cucumber": ("Dưa leo", "vn_dua_leo", False),
    "tomato": ("Cà chua", "vn_ca_chua", False),
    "herbs": ("Rau sống trộn", "vn_rau_song", False),
    "peanuts": ("Đậu phộng rang", "vn_dau_phong_rang", False),
    "rice cracker": ("Bánh tráng nướng", "vn_banh_trang_nuong", False),
    "sauce bowl": ("Nước mắm pha", "vn_nuoc_mam_pha", False),
    "fish sauce": ("Nước mắm pha", "vn_nuoc_mam_pha", False),
    "noodles": ("Bánh phở tươi", "vn_banh_pho", False),
    "broth soup": ("Nước dùng phở bò", "vn_nuoc_dung_pho", False),
}


@dataclass(frozen=True)
class HybridFusionDecision:
    """Explainable decision record produced by the multi-model router."""

    chosen_source: str
    multi_dish_detected: bool
    ood_conflict_warning: bool
    low_confidence_ood_warning: bool = False
    preserved_independent_items: list[str] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)


def map_english_object_to_vn(label: str) -> tuple[str, str, bool] | None:
    """Map an open-vocabulary detector or VLM English label to CaloLens metadata."""
    cleaned = " ".join(str(label or "").lower().replace("_", " ").replace("-", " ").split())
    if cleaned in ENGLISH_OBJECT_TO_VN:
        return ENGLISH_OBJECT_TO_VN[cleaned]
    for key, val in sorted(ENGLISH_OBJECT_TO_VN.items(), key=lambda kv: -len(kv[0])):
        if key in cleaned:
            return val
    return None


def fuse_multi_model_predictions(
    *,
    vn_vit_analysis: FoodAnalysisResponse | None = None,
    food101_top1: dict[str, Any] | None = None,
    detector_boxes: list[dict[str, Any]] | None = None,
    vlm_items: list[str] | None = None,
    detector_min_score: float = 0.30,
) -> tuple[FoodAnalysisResponse, HybridFusionDecision]:
    """Fuse predictions across ViT specialist, Food-101, Grounding DINO, and VLM.

    Rules:
    - Never double-count the main dish alongside its sub-ingredients.
    - ALWAYS preserve independent drinks/fruits caught by object detector or VLM.
    - Flag `ood_conflict_warning` when ViT-VN predicts a sticky-rice/noodle dish that conflicts
      with strong detector/VLM evidence (e.g., `chicken` + `rice` vs `Xôi xéo`).
    """
    reasons: list[str] = []
    preserved_drinks: list[str] = []
    ood_conflict = False
    low_conf_ood = False
    multi_dish = False

    base_items: list[FoodItemPrediction] = []
    dish_name: str | None = None
    chosen_source = "none"

    if vn_vit_analysis and vn_vit_analysis.food_items:
        base_items = list(vn_vit_analysis.food_items)
        dish_name = vn_vit_analysis.dish_name
        chosen_source = "vietnamese_vit_l16"
        top_conf = base_items[0].recognition_confidence or 0.0
        reasons.append(
            f"VietTung04 ViT-L-16 đề xuất '{dish_name}' ({round(top_conf * 100, 1)}%)."
        )
        if top_conf < LOW_CONF_OOD_THRESHOLD:
            low_conf_ood = True
            reasons.append(
                f"Cảnh báo OOD độ tin cậy thấp ({round(top_conf * 100, 1)}% < "
                f"{int(LOW_CONF_OOD_THRESHOLD * 100)}%): món ăn có thể nằm ngoài 38 lớp huấn luyện."
            )
    elif food101_top1 and food101_top1.get("label"):
        lbl = str(food101_top1["label"])
        sc = float(food101_top1.get("score", 0.0))
        mapped = map_english_object_to_vn(lbl)
        if mapped:
            name_vi, fid = mapped[0], mapped[1]
        else:
            name_vi, fid = map_hf_label_to_catalog(lbl)
        prior = estimate_by_serving_prior(name_vi)
        base_items = [
            FoodItemPrediction(
                id="f101_main",
                name=name_vi,
                matched_food_id=fid,
                estimated_weight_g=prior.estimated_weight_g,
                weight_range_g=(prior.lower_weight_g, prior.upper_weight_g),
                recognition_confidence=round(max(0.0, min(1.0, sc)), 4),
                portion_uncertainty="high",
                estimation_method="hf_classifier_serving_prior",
                model_version="nateraw/food",
            )
        ]
        dish_name = name_vi
        chosen_source = "food101_vit_base"
        reasons.append(f"Fallback Food-101 đề xuất '{name_vi}' ({round(sc * 100, 1)}%).")

    # Collect unique mapped concepts from Grounding DINO + VLM
    det_labels: list[tuple[str, float, str]] = []
    for box in detector_boxes or []:
        sc = float(box.get("score", 0.0))
        if sc < detector_min_score:
            continue
        lbl = str(box.get("label", ""))
        det_labels.append((lbl, sc, "grounding_dino"))
    for v_lbl in vlm_items or []:
        det_labels.append((str(v_lbl), 0.75, "smolvlm2_vlm"))

    seen_ids = {i.matched_food_id for i in base_items if i.matched_food_id}
    saw_rice = False
    saw_chicken = False

    for raw_lbl, sc, src in det_labels:
        mapped = map_english_object_to_vn(raw_lbl)
        if not mapped:
            continue
        name_vi, fid, is_independent = mapped
        if fid in {"vn_com_trang", "vn_com_ga_vang"}:
            saw_rice = True
        if fid in {"vn_ga_luoc", "vn_ga_nuong", "vn_ga_ran"}:
            saw_chicken = True

        if is_independent and fid not in seen_ids:
            prior = estimate_by_serving_prior(name_vi)
            base_items.append(
                FoodItemPrediction(
                    id=f"{src}_{fid}",
                    name=name_vi,
                    matched_food_id=fid,
                    estimated_weight_g=prior.estimated_weight_g,
                    weight_range_g=(prior.lower_weight_g, prior.upper_weight_g),
                    recognition_confidence=round(max(0.0, min(1.0, sc)), 4),
                    portion_uncertainty="high",
                    estimation_method="hf_classifier_serving_prior",
                    model_version=(
                        "IDEA-Research/grounding-dino-tiny"
                        if src == "grounding_dino"
                        else "CreatorJarvis/FoodExtract-Vision-SmolVLM2-500M-fine-tune"
                    ),
                )
            )
            seen_ids.add(fid)
            preserved_drinks.append(name_vi)
            multi_dish = True
            reasons.append(f"{src} phát hiện món độc lập '{name_vi}' ({round(sc * 100, 1)}%).")

    # Cross-model OOD conflict check: ViT says Xôi xéo, but detector/VLM sees rice + chicken
    main_id = base_items[0].matched_food_id if base_items else None
    if main_id == "vn_xoi_xeo" and saw_rice and saw_chicken:
        ood_conflict = True
        reasons.append(
            "Xung đột đa mô hình: ViT-VN (38 lớp) đoán 'Xôi xéo' nhưng detector/VLM thấy "
            "cả 'Cơm' + 'Gà' — có thể là 'Cơm gà' nằm ngoài 38 lớp huấn luyện."
        )

    if len(detector_boxes or []) >= 2:
        multi_dish = True

    if multi_dish or ood_conflict:
        chosen_source = "hybrid_ensemble"

    is_partial = bool(
        (vn_vit_analysis and vn_vit_analysis.is_partial_result)
        or ood_conflict
        or low_conf_ood
        or multi_dish
        or not base_items
    )

    fused = FoodAnalysisResponse(
        analysis_id=vn_vit_analysis.analysis_id if vn_vit_analysis else "hybrid_scan",
        status="needs_confirmation",
        dish_name=(
            " + ".join([dish_name or "Bữa ăn", *preserved_drinks])
            if preserved_drinks
            else dish_name
        ),
        food_items=base_items,
        is_partial_result=is_partial,
        notes=reasons,
    )
    decision = HybridFusionDecision(
        chosen_source=chosen_source,
        multi_dish_detected=multi_dish,
        ood_conflict_warning=ood_conflict,
        low_confidence_ood_warning=low_conf_ood,
        preserved_independent_items=preserved_drinks,
        reasons=reasons,
    )
    return fused, decision
