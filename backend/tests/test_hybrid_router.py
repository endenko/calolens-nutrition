"""Unit tests for the multi-model Hybrid AI fusion router."""

from app.services.hf_provider import (
    DEFAULT_HF_VIET_MODEL,
    build_analysis_from_hf_predictions,
)
from app.services.hybrid_router import (
    fuse_multi_model_predictions,
    map_english_object_to_vn,
)


def test_map_english_objects_for_vietnamese_nutrition() -> None:
    assert map_english_object_to_vn("milk tea cup") == ("Trà sữa", "vn_tra_sua", True)
    assert map_english_object_to_vn("grilled chicken") == ("Gà nướng", "vn_ga_nuong", False)
    assert map_english_object_to_vn("cucumber") == ("Dưa leo", "vn_dua_leo", False)
    assert map_english_object_to_vn("space rocket") is None


def test_hybrid_router_catches_ood_com_ga_and_preserves_milk_tea() -> None:
    vit_ood = build_analysis_from_hf_predictions(
        [{"label": "Xoi xeo", "score": 0.9332}, {"label": "Nem chua", "score": 0.0155}],
        model_version=DEFAULT_HF_VIET_MODEL,
        mode="multi_food",
    )
    fused, decision = fuse_multi_model_predictions(
        vn_vit_analysis=vit_ood,
        detector_boxes=[
            {"label": "rice", "score": 0.62, "box_norm": [0.1, 0.2, 0.5, 0.8]},
            {"label": "chicken", "score": 0.58, "box_norm": [0.2, 0.4, 0.45, 0.75]},
            {"label": "milk tea cup", "score": 0.74, "box_norm": [0.65, 0.15, 0.92, 0.52]},
        ],
        vlm_items=["chicken rice", "iced milk tea"],
    )
    assert decision.chosen_source == "hybrid_ensemble"
    assert decision.ood_conflict_warning is True
    assert decision.multi_dish_detected is True
    assert "Trà sữa" in decision.preserved_independent_items
    assert any(i.matched_food_id == "vn_tra_sua" for i in fused.food_items)
    assert fused.is_partial_result is True
    assert "Trà sữa" in (fused.dish_name or "")


def test_hybrid_router_falls_back_to_food101_when_no_vn_vit() -> None:
    fused, decision = fuse_multi_model_predictions(
        food101_top1={"label": "pizza", "score": 0.88},
    )
    assert decision.chosen_source == "food101_vit_base"
    assert fused.food_items[0].matched_food_id == "vn_pizza"
    assert decision.ood_conflict_warning is False
