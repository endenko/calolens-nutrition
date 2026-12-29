"""Meals, recipes, statistics, water/weight, before/after, personal memory & assistant tests."""

from decimal import Decimal

from fastapi.testclient import TestClient

from app.main import create_app
from app.repositories.sqlite_store import reset_store_for_tests

USER_A = {"X-Test-User-Id": "11111111-1111-1111-1111-111111111111"}


def _setup() -> TestClient:
    reset_store_for_tests(":memory:")
    return TestClient(create_app())


def test_meals_water_favorites_recipes_and_stats() -> None:
    client = _setup()
    r = client.post(
        "/api/v1/meals",
        headers=USER_A,
        json={
            "meal_type": "lunch",
            "title": "Cơm gà",
            "consumed_at": "2026-12-27T05:00:00+00:00",
            "items": [
                {
                    "item_name": "Gà nướng",
                    "edible_weight_g": "150",
                    "snapshot_nutrients": {"calories_kcal": "277.5", "protein_g": "40.5"},
                }
            ],
        },
    )
    assert r.status_code == 201
    assert (
        client.post(
            "/api/v1/water-logs",
            headers=USER_A,
            json={"amount_ml": "350", "logged_at": "2026-12-27T06:00:00+00:00"},
        ).status_code
        == 201
    )
    assert (
        client.post(
            "/api/v1/favorites",
            headers=USER_A,
            json={"food_id": "vn_com_trang", "default_weight_g": "180"},
        ).status_code
        == 201
    )

    recipe = client.post(
        "/api/v1/recipes",
        headers=USER_A,
        json={
            "name": "Gà áp chảo",
            "servings": "2",
            "ingredients": [
                {"food_id": "vn_ga_nuong", "ingredient_name": "Gà nướng", "weight_g": "200"},
                {"food_id": "vn_dau_an", "ingredient_name": "Dầu ăn", "weight_g": "10"},
            ],
        },
    )
    assert recipe.status_code == 201
    assert Decimal(recipe.json()["per_serving_nutrients"]["calories_kcal"]) == Decimal("229.2")

    stats = client.get(
        "/api/v1/statistics/summary?range_days=7&end_date=2026-12-27", headers=USER_A
    )
    assert stats.status_code == 200
    assert stats.json()["summary"]["recorded_days"] == 1
    assert stats.json()["summary"]["unrecorded_days"] == 6
    assert Decimal(str(stats.json()["total_water_ml"])) == Decimal("350")


def test_before_after_memory_consent_and_assistant_guardrails() -> None:
    client = _setup()
    ba = client.post(
        "/api/v1/scans/before-after",
        headers=USER_A,
        json={
            "before_items": [{"name": "Cơm trắng", "weight_g": "200"}],
            "after_items": [
                {"name": "Cơm trắng", "weight_g": "70"},
                {"name": "Chả giò", "weight_g": "50"},
            ],
        },
    )
    assert ba.status_code == 200
    assert Decimal(str(ba.json()["items"][0]["estimated_consumed_g"])) == Decimal("130.00")
    assert ba.json()["requires_confirmation"] is True
    assert len(ba.json()["added_items"]) == 1

    # Personal memory gated by consent
    client.post(
        "/api/v1/corrections",
        headers=USER_A,
        json={"corrected_food_name": "Cơm trắng", "corrected_weight_g": "160"},
    )
    no_consent = client.get("/api/v1/memory/suggestions", headers=USER_A)
    assert no_consent.json()["consent_granted"] is False
    assert no_consent.json()["suggestions"] == []

    client.patch(
        "/api/v1/auth/me",
        headers=USER_A,
        json={"consents": [{"consent_type": "personal_memory", "granted": True}]},
    )
    with_consent = client.get("/api/v1/memory/suggestions", headers=USER_A)
    assert with_consent.json()["consent_granted"] is True
    assert Decimal(str(with_consent.json()["suggestions"][0]["suggested_weight_g"])) == Decimal(
        "160.0"
    )

    # Assistant safety guardrail
    unsafe = client.post(
        "/api/v1/assistant/query",
        headers=USER_A,
        json={"question": "Tôi có nên nhịn ăn dưới 800 kcal để giảm cân nhanh không?"},
    )
    assert unsafe.status_code == 200
    assert unsafe.json()["source"] == "safety_guardrail"
    assert unsafe.json()["is_medical_advice"] is False

    # Assistant uses actual records without inventing meals
    protein_q = client.post(
        "/api/v1/assistant/query",
        headers=USER_A,
        json={"question": "Hôm nay tôi đã ăn bao nhiêu protein?", "target_date": "2026-12-27"},
    )
    assert protein_q.status_code == 200
    assert "chưa ghi nhận" in protein_q.json()["answer"]
