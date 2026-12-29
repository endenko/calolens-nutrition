"""Vietnamese search, full Decimal nutrition engine, recipes, and USDA/OFF client tests."""

from decimal import Decimal

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.repositories.sqlite_store import reset_store_for_tests
from app.schemas.nutrition import FoodNutritionRecord, NutrientProfile
from app.services.external_nutrition import OpenFoodFactsClient, USDAFoodDataClient
from app.services.nutrition_calculator import (
    calculate_consumed_portion,
    calculate_daily_totals,
    calculate_food_macros,
    calculate_recipe_nutrition,
    calculate_weekly_summary,
)

USER_A = {"X-Test-User-Id": "11111111-1111-1111-1111-111111111111"}


def _setup() -> TestClient:
    reset_store_for_tests(":memory:")
    return TestClient(create_app())


def test_diacritic_insensitive_vietnamese_search_and_custom_food() -> None:
    client = _setup()
    res = client.get("/api/v1/foods/search?q=com tam")
    assert res.status_code == 200
    names = [i["name_vi"] for i in res.json()["items"]]
    assert "Cơm tấm sườn trứng" in names

    res_pho = client.get("/api/v1/foods/search?q=pho bo")
    assert res_pho.status_code == 200
    assert any("Phở bò" in i["name_vi"] for i in res_pho.json()["items"])

    # Calculate with documented serving unit (plate = 180g)
    calc = client.post(
        "/api/v1/nutrition/calculate",
        json={"items": [{"food_id": "vn_com_trang", "quantity": "1", "unit": "plate"}]},
    )
    assert calc.status_code == 200
    totals = calc.json()["totals"]
    assert Decimal(totals["calories_kcal"]) == Decimal("234.0")
    # Missing sodium/sugar stay None
    assert totals["sodium_mg"] is None
    assert totals["sugar_g"] is None


def test_weekly_summary_excludes_unrecorded_days() -> None:
    meals = [
        {
            "consumed_at": "2026-12-21T05:00:00+00:00",
            "totals": {"calories_kcal": "1500", "protein_g": "80"},
        },
        {
            "consumed_at": "2026-12-22T05:00:00+00:00",
            "totals": {"calories_kcal": "1900", "protein_g": "100"},
        },
    ]
    d1 = calculate_daily_totals(meals, target_date="2026-12-21")
    d2 = calculate_daily_totals(meals, target_date="2026-12-22")
    d3 = calculate_daily_totals(meals, target_date="2026-12-23")  # unrecorded
    assert d3["has_records"] is False

    summary = calculate_weekly_summary([d1, d2, d3])
    assert summary["recorded_days"] == 2
    assert summary["unrecorded_days"] == 1
    assert summary["average_calories_kcal"] == Decimal("1700.0")
    assert summary["average_protein_g"] == Decimal("90.00")


def test_recipe_nutrition_and_consumed_portion() -> None:
    assert calculate_consumed_portion(
        Decimal("200"), Decimal("90"), non_edible_leftover_g=Decimal("20")
    ) == Decimal("130.00")

    chicken = FoodNutritionRecord(
        food_id="chicken",
        name_vi="Thịt gà",
        nutrients_per_100g=NutrientProfile(calories_kcal=Decimal("165"), protein_g=Decimal("31")),
        data_source="test",
        source_record_id="r1",
        source_version="v1",
    )
    oil = FoodNutritionRecord(
        food_id="oil",
        name_vi="Dầu ăn",
        nutrients_per_100g=NutrientProfile(calories_kcal=Decimal("884"), fat_g=Decimal("100")),
        data_source="test",
        source_record_id="r2",
        source_version="v1",
    )
    res = calculate_recipe_nutrition(
        [calculate_food_macros(chicken, Decimal("300")), calculate_food_macros(oil, Decimal("15"))],
        servings=Decimal("3"),
        cooked_yield_g=Decimal("300"),
    )
    assert res["total_nutrients"]["calories_kcal"] == Decimal("627.6")
    assert res["per_serving_nutrients"]["calories_kcal"] == Decimal("209.2")


@pytest.mark.asyncio
async def test_usda_and_off_clients_with_mock_transport() -> None:
    def usda_handler(_req: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "foods": [
                    {
                        "fdcId": 168878,
                        "description": "Rice, white, cooked",
                        "dataType": "SR Legacy",
                        "foodNutrients": [
                            {"nutrientId": 1008, "value": 130},
                            {"nutrientId": 1003, "value": 2.7},
                        ],
                    }
                ]
            },
        )

    usda = USDAFoodDataClient("dummy-key", transport=httpx.MockTransport(usda_handler))
    foods = await usda.search_foods("white rice")
    assert len(foods) == 1
    assert foods[0]["nutrients_per_100g"]["calories_kcal"] == Decimal("130")
    assert foods[0]["nutrients_per_100g"]["sodium_mg"] is None

    def off_handler(_req: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "status": 1,
                "product": {
                    "product_name": "Sữa tươi",
                    "nutriments": {"energy-kcal_100g": 62, "proteins_100g": 3.0},
                },
            },
        )

    off = OpenFoodFactsClient(transport=httpx.MockTransport(off_handler))
    prod = await off.lookup_barcode("8934567890128")
    assert prod is not None
    assert prod["nutrients_per_100g"]["calories_kcal"] == Decimal("62")
