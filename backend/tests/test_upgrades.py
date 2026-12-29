"""Tests for Pillow pixel QC, 67-food catalog, daily insights, scan stages, admin & AI tools."""

import io
from decimal import Decimal

from ai.evaluation.benchmark_runner import aggregate_seed_results, format_markdown_table
from datasets.validation.validate_manifest import validate_manifest_records
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

from app.api.v1.analysis import _resolve_provider
from app.main import create_app
from app.repositories.sqlite_store import reset_store_for_tests
from app.schemas.analysis import FoodAnalysisResponse, FoodItemPrediction
from app.services.ai_provider import FoodRecognitionProvider, ImagePayload
from app.services.daily_insights import generate_daily_insights
from app.services.image_quality import inspect_image_quality, preprocess_meal_image

USER_A = {"X-Test-User-Id": "11111111-1111-1111-1111-111111111111"}
ADMIN_HDR = {"X-Admin-Key": "dev-admin-key"}


def _make_jpeg_bytes(color: tuple[int, int, int], size: tuple[int, int] = (800, 600)) -> bytes:
    img = Image.new("RGB", size, color)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def _make_sharp_jpeg() -> bytes:
    img = Image.new("RGB", (800, 800), (140, 140, 140))
    draw = ImageDraw.Draw(img)
    for i in range(0, 800, 20):
        draw.line([(i, 0), (i, 800)], fill=(20, 20, 20), width=4)
        draw.line([(0, i), (800, i)], fill=(230, 230, 230), width=4)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


class _StubProvider(FoodRecognitionProvider):
    @property
    def provider_name(self) -> str:
        return "stub_upgrade"

    @property
    def model_version(self) -> str:
        return "stub-v3"

    async def analyze_image(
        self, image: ImagePayload, *, locale: str = "vi-VN", mode: str = "multi_food"
    ) -> FoodAnalysisResponse:
        return FoodAnalysisResponse(
            analysis_id="scan_stage_001",
            status="needs_confirmation",
            dish_name="Phở bò",
            food_items=[
                FoodItemPrediction(id="f1", name="Phở bò", estimated_weight_g=Decimal("500"))
            ],
        )


def test_pillow_pixel_quality_and_preprocessing() -> None:
    dark_report = inspect_image_quality(_make_jpeg_bytes((10, 10, 10)))
    assert dark_report.mean_brightness is not None and dark_report.mean_brightness < 45
    assert any("quá tối" in w for w in dark_report.warnings)

    bright_report = inspect_image_quality(_make_jpeg_bytes((252, 252, 252)))
    assert bright_report.overexposed_ratio is not None and bright_report.overexposed_ratio > 0.35
    assert any("cháy sáng" in w for w in bright_report.warnings)

    sharp_bytes = _make_sharp_jpeg()
    sharp_report = inspect_image_quality(sharp_bytes)
    assert sharp_report.status == "pass"
    assert sharp_report.sharpness_score is not None and sharp_report.sharpness_score >= 120

    processed = preprocess_meal_image(sharp_bytes, max_side_px=400, rotate_degrees=90)
    with Image.open(io.BytesIO(processed)) as out:
        assert max(out.size) <= 400


def test_expanded_vietnamese_food_catalog_and_daily_insights() -> None:
    reset_store_for_tests(":memory:")
    client = TestClient(create_app())
    foods = client.get("/api/v1/foods?page=1&page_size=100").json()
    assert foods["pagination"]["total_items"] >= 55

    for query in ("banh xeo", "cao lau", "bun cha", "tra dao", "dau phu", "ngu coc"):
        res = client.get(f"/api/v1/foods/search?q={query}")
        assert res.status_code == 200
        assert len(res.json()["items"]) >= 1, f"Expected match for {query}"

    empty_ins = generate_daily_insights({"has_records": False, "meal_count": 0, "totals": {}})
    assert empty_ins[0]["category"] == "empty"

    logged_ins = generate_daily_insights(
        {
            "has_records": True,
            "meal_count": 2,
            "totals": {"protein_g": "60", "carbs_g": "150", "fat_g": "40", "fiber_g": None},
        },
        total_water_ml=Decimal("500"),
        meal_types_recorded=["breakfast", "lunch"],
    )
    cats = {i["category"] for i in logged_ins}
    assert {"meals", "macros", "data_completeness", "hydration"} <= cats


def test_scan_stages_admin_endpoints_security_headers_and_web_admin() -> None:
    reset_store_for_tests(":memory:")
    app = create_app()
    app.dependency_overrides[_resolve_provider] = lambda: _StubProvider()
    client = TestClient(app)

    # Security headers & mounted Web Admin HTML
    admin_html = client.get("/admin/")
    assert admin_html.status_code == 200
    assert "CaloLens Admin" in admin_html.text
    assert admin_html.headers.get("X-Content-Type-Options") == "nosniff"
    assert admin_html.headers.get("X-Frame-Options") == "DENY"

    # Admin endpoints fail closed without valid key
    assert client.get("/api/v1/admin/overview").status_code == 403
    assert client.get("/api/v1/admin/overview", headers={"X-Admin-Key": "wrong"}).status_code == 403

    ov = client.get("/api/v1/admin/overview", headers=ADMIN_HDR)
    assert ov.status_code == 200
    assert ov.json()["foods_total"] >= 55

    # Verify a food & confirm audit log recorded
    vf = client.patch(
        "/api/v1/admin/foods/vn_com_trang/verify",
        headers=ADMIN_HDR,
        json={"verification_status": "verified"},
    )
    assert vf.status_code == 200
    assert vf.json()["verification_status"] == "verified"

    mv = client.post(
        "/api/v1/admin/model-versions",
        headers=ADMIN_HDR,
        json={"model_name": "yolov8s-seg", "version": "0.1.0", "task_type": "segmentation"},
    )
    assert mv.status_code == 201

    logs = client.get("/api/v1/admin/audit-logs", headers=ADMIN_HDR).json()["items"]
    assert any(entry["action"] == "food_verify" for entry in logs)

    # Scan authentic timestamped stages
    sharp = _make_sharp_jpeg()
    scan = client.post(
        "/api/v1/scans",
        headers=USER_A,
        files={"file": ("pho.jpg", sharp, "image/jpeg")},
    )
    assert scan.status_code == 201
    stages_resp = client.get(f"/api/v1/scans/{scan.json()['id']}/stages", headers=USER_A)
    assert stages_resp.status_code == 200
    stage_names = [s["stage"] for s in stages_resp.json()["stages"]]
    assert stage_names == [
        "image_quality",
        "food_detection",
        "nutrition_lookup",
        "clarification_generation",
        "ready",
    ]


def test_benchmark_runner_and_manifest_validator() -> None:
    agg = aggregate_seed_results(
        [
            {
                "experiment_id": "E0",
                "seed": 0,
                "metrics": {"mae_kcal": 120.0, "top1_accuracy": 0.7},
            },
            {
                "experiment_id": "E0",
                "seed": 1,
                "metrics": {"mae_kcal": 140.0, "top1_accuracy": 0.8},
            },
        ]
    )
    assert agg["E0"]["mae_kcal"]["mean"] == 130.0
    table = format_markdown_table(agg)
    assert "| E0 |" in table and "130.0000" in table

    good = [
        {
            "image_id": "i1",
            "meal_id": "m1",
            "angle": "top",
            "split": "train",
            "nutrition_source": "fct",
            "measured_weight_g": 180,
        },
        {
            "image_id": "i2",
            "meal_id": "m1",
            "angle": "side",
            "split": "train",
            "nutrition_source": "fct",
            "measured_weight_g": 180,
        },
        {
            "image_id": "i3",
            "meal_id": "m2",
            "angle": "top",
            "split": "test",
            "nutrition_source": "fct",
            "measured_weight_g": 200,
        },
    ]
    assert validate_manifest_records(good) == []

    bad = [
        {
            "image_id": "i1",
            "meal_id": "m1",
            "angle": "top",
            "split": "train",
            "nutrition_source": "fct",
            "measured_weight_g": -5,
            "image_path": "datasets/private/a.jpg",
        },
        {
            "image_id": "i2",
            "meal_id": "m1",
            "angle": "side",
            "split": "test",
            "nutrition_source": "fct",
        },
    ]
    errs = validate_manifest_records(bad)
    assert any("DATA LEAKAGE" in e for e in errs)
    assert any("positive" in e for e in errs)
    assert any("forbidden private path" in e for e in errs)
