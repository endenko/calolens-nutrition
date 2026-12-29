"""Regression tests for timezone boundaries, rate limit, clarification, stats & assistant."""

from decimal import Decimal

from fastapi.testclient import TestClient

from app.api.v1.analysis import _resolve_provider
from app.main import create_app
from app.middleware.rate_limit import RateLimitMiddleware
from app.repositories.sqlite_store import reset_store_for_tests
from app.schemas.analysis import FoodAnalysisResponse, FoodItemPrediction
from app.services.ai_provider import FoodRecognitionProvider, ImagePayload
from app.services.clarification_engine import apply_clarification_answers
from app.services.nutrition_assistant import answer_nutrition_question
from app.services.nutrition_calculator import to_local_date_str

USER_A = {"X-Test-User-Id": "11111111-1111-1111-1111-111111111111"}

_MINI_PNG = (
    b"\x89PNG\r\n\x1a\n"
    b"\x00\x00\x00\rIHDR\x00\x00\x03\x20\x00\x00\x02\x58\x08\x02\x00\x00\x00" + b"\x00" * 64
)


class _StubProvider(FoodRecognitionProvider):
    @property
    def provider_name(self) -> str:
        return "stub"

    @property
    def model_version(self) -> str:
        return "stub-v2"

    async def analyze_image(
        self, image: ImagePayload, *, locale: str = "vi-VN", mode: str = "multi_food"
    ) -> FoodAnalysisResponse:
        return FoodAnalysisResponse(
            analysis_id="scan_audit_001",
            status="needs_confirmation",
            dish_name="Cơm tấm",
            food_items=[
                FoodItemPrediction(
                    id="f1",
                    name="Cơm trắng",
                    estimated_weight_g=Decimal("180"),
                    weight_range_g=(Decimal("140"), Decimal("220")),
                    portion_uncertainty="medium",
                )
            ],
        )


def test_timezone_utc_plus_7_boundary_in_stats_and_assistant() -> None:
    reset_store_for_tests(":memory:")
    client = TestClient(create_app())

    # 2026-12-26T18:30:00Z is 2026-12-27 01:30 in Asia/Ho_Chi_Minh (UTC+7)
    utc_late = "2026-12-26T18:30:00+00:00"
    assert to_local_date_str(utc_late, "Asia/Ho_Chi_Minh") == "2026-12-27"

    client.post(
        "/api/v1/meals",
        headers=USER_A,
        json={
            "meal_type": "lunch",
            "title": "Ăn khuya UTC+7",
            "consumed_at": utc_late,
            "items": [
                {
                    "item_name": "Phở bò",
                    "edible_weight_g": "500",
                    "snapshot_nutrients": {"calories_kcal": "440", "protein_g": "26"},
                }
            ],
        },
    )
    client.post(
        "/api/v1/water-logs",
        headers=USER_A,
        json={"amount_ml": "250", "logged_at": utc_late},
    )

    stats = client.get(
        "/api/v1/statistics/summary?preset=today&end_date=2026-12-27",
        headers=USER_A,
    )
    assert stats.status_code == 200
    body = stats.json()
    assert body["summary"]["recorded_days"] == 1
    assert Decimal(str(body["total_water_ml"])) == Decimal("250")
    assert body["meal_type_distribution"] == {"lunch": 1}
    assert body["previous_period_summary"]["recorded_days"] == 0

    meals = client.get("/api/v1/meals", headers=USER_A).json()["items"]
    lunch_q = answer_nutrition_question(
        "Bữa trưa hôm nay gồm những gì?",
        meals=meals,
        target_date="2026-12-27",
        tz_name="Asia/Ho_Chi_Minh",
    )
    assert "Phở bò" in lunch_q["answer"]


def test_rate_limit_middleware_enforces_429_and_exempts_health() -> None:
    from fastapi import FastAPI

    mini = FastAPI()
    mini.add_middleware(RateLimitMiddleware, limit_per_minute=2)

    @mini.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @mini.get("/ping")
    async def ping() -> dict[str, str]:
        return {"ping": "pong"}

    client = TestClient(mini)
    # /health is exempt
    for _ in range(5):
        assert client.get("/health").status_code == 200
    assert client.get("/ping", headers=USER_A).status_code == 200
    assert client.get("/ping", headers=USER_A).status_code == 200
    limited = client.get("/ping", headers=USER_A)
    assert limited.status_code == 429
    assert limited.json()["error"]["code"] == "RATE_LIMIT_EXCEEDED"
    assert limited.headers.get("Retry-After")


def test_clarification_engine_handles_all_fields_and_skips() -> None:
    analysis = FoodAnalysisResponse(
        analysis_id="c1",
        status="needs_confirmation",
        food_items=[
            FoodItemPrediction(id="1", name="Cơm trắng", estimated_weight_g=Decimal("180")),
            FoodItemPrediction(id="2", name="Phở bò", estimated_weight_g=Decimal("500")),
            FoodItemPrediction(id="3", name="Trà sữa", estimated_weight_g=Decimal("500")),
            FoodItemPrediction(id="4", name="Cà phê sữa đá", estimated_weight_g=Decimal("200")),
            FoodItemPrediction(id="5", name="Rau muống xào", estimated_weight_g=Decimal("120")),
        ],
    )
    updated = apply_clarification_answers(
        analysis,
        {
            "rice_portion": "210g",
            "broth_consumed": "Không",
            "cup_volume_ml": "700 ml",
            "milk_tea_sugar": "50%",
            "condensed_milk": "Ít",
            "cooking_oil": "Chiên ngập dầu",
        },
    )
    by_name = {i.name: i for i in updated.food_items}
    assert by_name["Cơm trắng"].estimated_weight_g == Decimal("210.0")
    assert by_name["Cơm trắng"].estimation_method == "user_measured"
    assert by_name["Phở bò"].estimated_weight_g == Decimal("440.0")
    assert by_name["Trà sữa"].estimated_weight_g == Decimal("595.0")
    assert by_name["Cà phê sữa đá"].estimated_weight_g == Decimal("160.0")
    assert by_name["Rau muống xào"].estimated_weight_g == Decimal("141.6")

    # Skip / uncertain keeps original weights unchanged
    skipped = apply_clarification_answers(analysis, {"rice_portion": "Không chắc"})
    assert skipped.food_items[0].estimated_weight_g == Decimal("180")


def test_assistant_week_comparison_and_swap_simulation() -> None:
    meals = [
        {
            "meal_type": "lunch",
            "consumed_at": "2026-12-27T05:00:00+00:00",
            "totals": {"calories_kcal": "1800"},
            "items": [],
        },
        {
            "meal_type": "lunch",
            "consumed_at": "2026-12-19T05:00:00+00:00",
            "totals": {"calories_kcal": "2000"},
            "items": [],
        },
    ]
    cmp_res = answer_nutrition_question(
        "So sánh dinh dưỡng tuần này và tuần trước",
        meals=meals,
        target_date="2026-12-27",
    )
    assert "1800.0" in cmp_res["answer"]
    assert "2000.0" in cmp_res["answer"]

    swap = answer_nutrition_question(
        "Nếu thay 180g cơm bằng 120g thì thay đổi bao nhiêu?",
        meals=meals,
        target_date="2026-12-27",
    )
    assert swap["source"] == "deterministic_swap_simulation"
    assert swap["data"]["delta_kcal"] == "-78.0"


def test_pagination_delete_endpoints_multi_angle_and_items_override() -> None:
    reset_store_for_tests(":memory:")
    app = create_app()
    app.dependency_overrides[_resolve_provider] = lambda: _StubProvider()
    client = TestClient(app)

    # Multi-angle upload
    scan = client.post(
        "/api/v1/scans",
        headers=USER_A,
        files=[
            ("file", ("top.png", _MINI_PNG, "image/png")),
            ("secondary_file", ("side.png", _MINI_PNG, "image/png")),
        ],
    )
    assert scan.status_code == 201
    assert scan.json()["image_quality"]["has_secondary_angle"] is True

    # Confirm with items_override editing weight + adding an unmatched custom item
    confirm = client.post(
        f"/api/v1/scans/{scan.json()['id']}/confirm",
        headers=USER_A,
        json={
            "meal_type": "dinner",
            "items_override": [
                {
                    "id": "f1",
                    "name": "Cơm trắng",
                    "estimated_weight_g": "100",
                    "nutrition_source": "calolens_vn_seed:seed-vn_com_trang",
                },
                {
                    "id": "f2",
                    "name": "Sốt tự pha",
                    "estimated_weight_g": "20",
                    "calories_kcal": "40",
                    "nutrition_source": "user_provided",
                },
            ],
        },
    )
    assert confirm.status_code == 200
    assert Decimal(str(confirm.json()["meal"]["totals"]["calories_kcal"])) == Decimal("170.0")

    # Pagination on /meals
    meals_page = client.get("/api/v1/meals?page=1&page_size=1", headers=USER_A)
    assert meals_page.status_code == 200
    assert meals_page.json()["pagination"]["total_items"] == 1

    # Delete endpoints for water, weight, favorites
    w_id = client.post("/api/v1/water-logs", headers=USER_A, json={"amount_ml": "200"}).json()["id"]
    assert client.delete(f"/api/v1/water-logs/{w_id}", headers=USER_A).status_code == 204
    assert client.delete(f"/api/v1/water-logs/{w_id}", headers=USER_A).status_code == 404

    wt_id = client.post("/api/v1/weight-logs", headers=USER_A, json={"weight_kg": "65"}).json()[
        "id"
    ]
    assert client.delete(f"/api/v1/weight-logs/{wt_id}", headers=USER_A).status_code == 204

    assert (
        client.post(
            "/api/v1/favorites", headers=USER_A, json={"food_id": "vn_com_trang"}
        ).status_code
        == 201
    )
    assert client.delete("/api/v1/favorites/vn_com_trang", headers=USER_A).status_code == 204
    assert client.delete("/api/v1/favorites/vn_com_trang", headers=USER_A).status_code == 404
