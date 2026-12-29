"""Regression tests for CaloLens v7 upgrades: piece-count clarification & low-conf OOD guard."""

from decimal import Decimal

from app.schemas.analysis import FoodAnalysisResponse, FoodItemPrediction
from app.services.clarification_engine import (
    RuleBasedClarificationEngine,
    apply_clarification_answers,
)
from app.services.hybrid_router import (
    LOW_CONF_OOD_THRESHOLD,
    fuse_multi_model_predictions,
)


def test_goi_cuon_item_count_question_and_scaling() -> None:
    analysis = FoodAnalysisResponse(
        analysis_id="test_gc",
        status="needs_confirmation",
        dish_name="Gỏi cuốn tôm thịt",
        food_items=[
            FoodItemPrediction(
                id="gc1",
                name="Gỏi cuốn tôm thịt",
                estimated_weight_g=Decimal(80),
                portion_uncertainty="high",
            )
        ],
    )
    qs = RuleBasedClarificationEngine().generate_questions(analysis)
    assert any(q.field == "item_count" and "4 cuốn" in q.options for q in qs)

    updated = apply_clarification_answers(analysis, {"item_count": "4 cuốn"})
    assert updated.food_items[0].estimated_weight_g == Decimal("320.0")
    assert updated.food_items[0].portion_uncertainty == "low"

    skipped = apply_clarification_answers(analysis, {"item_count": "Chưa rõ"})
    assert skipped.food_items[0].estimated_weight_g == Decimal(80)


def test_low_confidence_ood_warning_and_coffee_glass_preserved() -> None:
    low_conf = FoodAnalysisResponse(
        analysis_id="test_ood",
        status="needs_confirmation",
        dish_name="Bánh pía",
        food_items=[
            FoodItemPrediction(
                id="vn1",
                name="Bánh pía",
                matched_food_id="vn_banh_pia",
                estimated_weight_g=Decimal(75),
                recognition_confidence=0.242,
                portion_uncertainty="high",
            )
        ],
    )
    assert 0.242 < LOW_CONF_OOD_THRESHOLD
    fused, decision = fuse_multi_model_predictions(
        vn_vit_analysis=low_conf,
        detector_boxes=[{"label": "watermelon", "score": 0.46}],
    )
    assert decision.low_confidence_ood_warning is True
    assert fused.is_partial_result is True
    assert "Dưa hấu" in decision.preserved_independent_items

    bm_cafe = FoodAnalysisResponse(
        analysis_id="test_bm",
        status="needs_confirmation",
        dish_name="Bánh mì thịt",
        food_items=[
            FoodItemPrediction(
                id="bm1",
                name="Bánh mì thịt",
                matched_food_id="vn_banh_mi_thit",
                estimated_weight_g=Decimal(175),
                recognition_confidence=0.999,
                portion_uncertainty="medium",
            )
        ],
    )
    fused2, dec2 = fuse_multi_model_predictions(
        vn_vit_analysis=bm_cafe,
        detector_boxes=[{"label": "coffee glass", "score": 0.42}],
    )
    assert dec2.low_confidence_ood_warning is False
    assert "Cà phê sữa đá" in dec2.preserved_independent_items
    assert "Cà phê sữa đá" in (fused2.dish_name or "")
