"""Tests for upgraded VLM pipeline, model diagnostics, preprocessing, and Atwater audit."""

import io
import json
from decimal import Decimal
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

from app.api.v1.analysis import _resolve_provider
from app.core.config import Settings
from app.core.errors import AppError
from app.main import create_app
from app.repositories.sqlite_store import reset_store_for_tests
from app.schemas.analysis import FoodAnalysisResponse, FoodItemPrediction
from app.services.ai_provider import FoodRecognitionProvider, ImagePayload
from app.services.nutrition_calculator import audit_atwater_consistency
from app.services.nutrition_matcher import _food_to_record
from app.services.vlm_providers import (
    DEFAULT_GEMINI_MODEL,
    GeminiVisionProvider,
    OpenAIVisionProvider,
    get_gemini_model_warning,
    get_recognition_provider,
    inspect_ai_runtime,
)

USER_A = {"X-Test-User-Id": "11111111-1111-1111-1111-111111111111"}
REPO_ROOT = Path(__file__).resolve().parents[2]
SEED_PATH = REPO_ROOT / "backend" / "app" / "data" / "vietnamese_foods_seed.json"


def _make_large_jpeg(size: tuple[int, int] = (1600, 1200)) -> bytes:
    img = Image.new("RGB", size, (130, 130, 130))
    draw = ImageDraw.Draw(img)
    for i in range(0, size[0], 40):
        draw.line([(i, 0), (i, size[1])], fill=(20, 20, 20), width=4)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=95)
    return buf.getvalue()


class _RecordingMultiAngleProvider(FoodRecognitionProvider):
    def __init__(self) -> None:
        self.received_images: list[ImagePayload] = []

    @property
    def provider_name(self) -> str:
        return "recording_stub"

    @property
    def model_version(self) -> str:
        return "rec-v1"

    @property
    def supports_multi_angle(self) -> bool:
        return True

    async def analyze_image(
        self, image: ImagePayload, *, locale: str = "vi-VN", mode: str = "multi_food"
    ) -> FoodAnalysisResponse:
        return await self.analyze_images([image], locale=locale, mode=mode)

    async def analyze_images(
        self, images: list[ImagePayload], *, locale: str = "vi-VN", mode: str = "multi_food"
    ) -> FoodAnalysisResponse:
        self.received_images = list(images)
        return FoodAnalysisResponse(
            analysis_id="scan_multi_001",
            status="needs_confirmation",
            dish_name="Mì Quảng",
            food_items=[
                FoodItemPrediction(
                    id="m1",
                    name="Sợi mì Quảng",
                    estimated_weight_g=Decimal("180"),
                    weight_range_g=(Decimal("150"), Decimal("210")),
                    portion_uncertainty="medium",
                    estimation_method="multi_angle",
                    model_version=self.model_version,
                )
            ],
        )


@pytest.mark.asyncio
async def test_gemini_uses_header_auth_modern_model_multi_angle_and_strips_calories() -> None:
    captured: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["api_key_header"] = request.headers.get("x-goog-api-key")
        body = json.loads(request.content.decode("utf-8"))
        captured["temperature"] = body["generationConfig"]["temperature"]
        captured["image_count"] = sum(1 for p in body["contents"][0]["parts"] if "inline_data" in p)
        return httpx.Response(
            200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": json.dumps(
                                        {
                                            "dish_name": "Phở bò",
                                            "estimated_total_kcal": 9999,
                                            "food_items": [
                                                {
                                                    "id": "p1",
                                                    "name": "Bánh phở tươi",
                                                    "estimated_weight_g": 180,
                                                    "weight_range_g": [150, 210],
                                                    "calories_kcal": 777,
                                                    "portion_uncertainty": "medium",
                                                }
                                            ],
                                        }
                                    )
                                }
                            ]
                        }
                    }
                ]
            },
        )

    provider = GeminiVisionProvider("secret-key-xyz", transport=httpx.MockTransport(handler))
    assert provider.model_version == DEFAULT_GEMINI_MODEL
    assert DEFAULT_GEMINI_MODEL == "gemini-3.5-flash-lite"
    result = await provider.analyze_images(
        [
            ImagePayload(content=b"img1", content_type="image/jpeg", angle="top_down"),
            ImagePayload(content=b"img2", content_type="image/jpeg", angle="side_45"),
        ]
    )
    assert "key=" not in str(captured["url"])
    assert captured["api_key_header"] == "secret-key-xyz"
    assert captured["temperature"] == 0.1
    assert captured["image_count"] == 2
    assert result.estimated_total_kcal is None
    assert result.food_items[0].calories_kcal is None
    assert result.food_items[0].estimation_method == "multi_angle"
    assert result.food_items[0].model_version == "gemini-3.5-flash-lite"


@pytest.mark.asyncio
async def test_gemini_error_mapping_rate_limit_and_timeout() -> None:
    rate_limited = GeminiVisionProvider(
        "k",
        transport=httpx.MockTransport(lambda _r: httpx.Response(429, text="quota")),
    )
    with pytest.raises(AppError) as exc_429:
        await rate_limited.analyze_image(ImagePayload(content=b"x", content_type="image/jpeg"))
    assert exc_429.value.code == "AI_RATE_LIMITED"
    assert exc_429.value.status_code == 429

    def raise_timeout(_r: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timeout")

    timed_out = GeminiVisionProvider("k", transport=httpx.MockTransport(raise_timeout))
    with pytest.raises(AppError) as exc_to:
        await timed_out.analyze_image(ImagePayload(content=b"x", content_type="image/jpeg"))
    assert exc_to.value.code == "AI_TIMEOUT"
    assert exc_to.value.status_code == 504


@pytest.mark.asyncio
async def test_openai_compatible_local_endpoint_and_multi_angle() -> None:
    captured: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["auth"] = request.headers.get("Authorization")
        body = json.loads(request.content.decode("utf-8"))
        captured["model"] = body["model"]
        captured["img_count"] = sum(
            1 for c in body["messages"][1]["content"] if c["type"] == "image_url"
        )
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "dish_name": "Cơm gà",
                                    "food_items": [
                                        {
                                            "id": "c1",
                                            "name": "Cơm nấu nước luộc gà",
                                            "estimated_weight_g": 180,
                                            "weight_range_g": [150, 210],
                                            "calories_kcal": 444,
                                        }
                                    ],
                                }
                            )
                        }
                    }
                ]
            },
        )

    settings = Settings(
        ai_vlm_provider="openai_compatible",
        openai_base_url="http://127.0.0.1:11434/v1/",
        openai_model="qwen2.5-vl-7b",
        openai_api_key=None,
    )
    resolved = get_recognition_provider(settings)
    assert isinstance(resolved, OpenAIVisionProvider)
    assert resolved.provider_name == "openai_compatible"

    provider = OpenAIVisionProvider(
        None,
        model="qwen2.5-vl-7b",
        base_url="http://127.0.0.1:11434/v1/",
        provider_label="openai_compatible",
        transport=httpx.MockTransport(handler),
    )
    res = await provider.analyze_images(
        [
            ImagePayload(content=b"a", content_type="image/jpeg"),
            ImagePayload(content=b"b", content_type="image/jpeg"),
        ]
    )
    assert captured["url"] == "http://127.0.0.1:11434/v1/chat/completions"
    assert captured["auth"] is None
    assert captured["img_count"] == 2
    assert res.food_items[0].calories_kcal is None
    assert res.food_items[0].model_version == "qwen2.5-vl-7b"


def test_runtime_diagnostics_and_deprecation_warnings_never_leak_keys() -> None:
    assert get_gemini_model_warning("gemini-2.0-flash") is not None
    assert get_gemini_model_warning("gemini-2.5-flash") is not None
    assert get_gemini_model_warning("gemini-3.5-flash-lite") is None

    s = Settings(
        ai_vlm_provider="gemini",
        gemini_api_key="super-secret-value",
        gemini_model="gemini-2.0-flash",
    )
    diag = inspect_ai_runtime(s, repo_root=REPO_ROOT)
    dumped = json.dumps(diag)
    assert "super-secret-value" not in dumped
    assert diag["active"]["provider"] == "gemini"
    assert diag["active"]["model_version"] == "gemini-2.0-flash"
    assert any("ngừng hoạt động" in w for w in diag["warnings"])


def test_create_scan_preprocesses_forwards_multi_angle_and_exposes_model_status() -> None:
    reset_store_for_tests(":memory:")
    app = create_app()
    recorder = _RecordingMultiAngleProvider()
    app.dependency_overrides[_resolve_provider] = lambda: recorder
    client = TestClient(app)

    status_resp = client.get("/api/v1/models/status")
    assert status_resp.status_code == 200
    assert status_resp.json()["active"]["model_version"] == "rec-v1"

    ready_resp = client.get("/ready")
    assert ready_resp.status_code == 200
    assert "ai_model_version" in ready_resp.json()["checks"]

    large_jpg = _make_large_jpeg((1600, 1200))
    scan = client.post(
        "/api/v1/scans",
        headers=USER_A,
        files=[
            ("file", ("top.jpg", large_jpg, "image/jpeg")),
            ("secondary_file", ("side.jpg", large_jpg, "image/jpeg")),
        ],
    )
    assert scan.status_code == 201
    assert len(recorder.received_images) == 2
    assert recorder.received_images[0].angle == "top_down"
    assert recorder.received_images[1].angle == "side_45"
    # Preprocessed image must be resized down to <= 1280px max side
    with Image.open(io.BytesIO(recorder.received_images[0].content)) as sent_img:
        assert max(sent_img.size) <= 1280
    body = scan.json()
    assert body["image_quality"]["preprocessed"] is True
    assert body["image_quality"]["multi_angle_sent"] is True
    assert body["image_quality"]["ai_model_version"] == "rec-v1"
    detect_stage = next(s for s in body["stages"] if s["stage"] == "food_detection")
    assert "model=rec-v1" in detect_stage["detail"]
    assert "images=2" in detect_stage["detail"]


def test_seed_catalog_atwater_consistency() -> None:
    foods = list(json.loads(SEED_PATH.read_text(encoding="utf-8"))["foods"])
    assert len(foods) >= 78
    flagged = [
        audit_atwater_consistency(_food_to_record(f))
        for f in foods
    ]
    severe = [r for r in flagged if r["status"] == "review" and r["delta_pct"] > Decimal("20")]
    assert severe == [], f"Unexpected severe Atwater outliers: {severe}"
