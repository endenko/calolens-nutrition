"""Comprehensive audit of active AI models, local runtime, Atwater energy consistency,
and mock-transport VLM protocol verification.

HONESTY NOTE:
- Runtime diagnostics reflect the REAL machine environment (no secrets printed).
- VLM adapter checks use `httpx.MockTransport` strictly to verify HTTP headers, model IDs,
  multi-angle payloads, calorie stripping, and deterministic DB recalculation (NOT live API calls).
"""

from __future__ import annotations

import asyncio
import json
import sys
from decimal import Decimal
from pathlib import Path
from typing import Any

import httpx

ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.config import get_settings  # noqa: E402
from app.services.ai_provider import ImagePayload  # noqa: E402
from app.services.nutrition_calculator import audit_atwater_consistency  # noqa: E402
from app.services.nutrition_matcher import (  # noqa: E402
    _food_to_record,
    enrich_analysis_with_nutrition,
)
from app.services.vlm_providers import (  # noqa: E402
    GeminiVisionProvider,
    OpenAIVisionProvider,
    get_gemini_model_warning,
    inspect_ai_runtime,
)

SEED_PATH = BACKEND_DIR / "app" / "data" / "vietnamese_foods_seed.json"
DEMO_DIR = ROOT / "datasets" / "demo_samples"


def _audit_seed_atwater(foods: list[dict[str, Any]]) -> list[dict[str, Any]]:
    flagged: list[dict[str, Any]] = []
    for raw in foods:
        rec = _food_to_record(raw)
        res = audit_atwater_consistency(rec)
        if res["status"] != "ok":
            flagged.append({**res, "name_vi": rec.name_vi, "category": raw.get("category")})
    return flagged


async def _verify_vlm_adapters(foods: list[dict[str, Any]]) -> dict[str, Any]:
    mi_quang = (DEMO_DIR / "mi_quang.jpg").read_bytes()
    pho_bo = (DEMO_DIR / "pho_bo.jpg").read_bytes()
    seen: dict[str, Any] = {}

    def gemini_handler(request: httpx.Request) -> httpx.Response:
        seen["gemini_url"] = str(request.url)
        seen["gemini_key_in_header"] = "x-goog-api-key" in request.headers
        seen["gemini_key_in_query"] = "key=" in str(request.url)
        body = json.loads(request.content.decode("utf-8"))
        parts = body["contents"][0]["parts"]
        seen["gemini_inline_images"] = sum(1 for p in parts if "inline_data" in p)
        fake_llm_json = {
            "dish_name": "Mì Quảng",
            "estimated_total_kcal": 9999,
            "food_items": [
                {
                    "id": "i1",
                    "name": "Sợi mì Quảng",
                    "estimated_weight_g": 180,
                    "weight_range_g": [150, 210],
                    "calories_kcal": 999,
                    "portion_uncertainty": "medium",
                },
                {
                    "id": "i2",
                    "name": "Đậu phộng rang",
                    "estimated_weight_g": 15,
                    "weight_range_g": [10, 20],
                    "calories_kcal": 888,
                    "portion_uncertainty": "medium",
                },
                {
                    "id": "i3",
                    "name": "Trà sữa",
                    "estimated_weight_g": 500,
                    "weight_range_g": [450, 550],
                    "calories_kcal": 777,
                    "portion_uncertainty": "medium",
                },
            ],
        }
        return httpx.Response(
            200,
            json={"candidates": [{"content": {"parts": [{"text": json.dumps(fake_llm_json)}]}}]},
        )

    gemini = GeminiVisionProvider(
        "dummy-test-key",
        transport=httpx.MockTransport(gemini_handler),
    )
    g_raw = await gemini.analyze_images(
        [
            ImagePayload(content=mi_quang, content_type="image/jpeg", angle="top_down"),
            ImagePayload(content=pho_bo, content_type="image/jpeg", angle="side_45"),
        ]
    )
    g_enriched = enrich_analysis_with_nutrition(g_raw, foods)
    seen["gemini_model_version"] = g_raw.food_items[0].model_version
    seen["gemini_stripped_hallucinated_kcal"] = all(
        i.calories_kcal is None for i in g_raw.food_items
    )
    seen["gemini_multi_angle_method"] = g_raw.food_items[0].estimation_method
    seen["gemini_db_total_kcal"] = str(g_enriched.estimated_total_kcal)

    def openai_handler(request: httpx.Request) -> httpx.Response:
        seen["openai_url"] = str(request.url)
        body = json.loads(request.content.decode("utf-8"))
        user_content = body["messages"][1]["content"]
        seen["openai_images"] = sum(1 for c in user_content if c.get("type") == "image_url")
        fake_llm_json = {
            "dish_name": "Cơm gà",
            "food_items": [
                {
                    "id": "o1",
                    "name": "Cơm nấu nước luộc gà",
                    "estimated_weight_g": 180,
                    "weight_range_g": [150, 210],
                    "calories_kcal": 555,
                    "portion_uncertainty": "medium",
                }
            ],
        }
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": json.dumps(fake_llm_json)}}]},
        )

    local_qwen = OpenAIVisionProvider(
        None,
        model="qwen2.5-vl-7b",
        base_url="http://127.0.0.1:11434/v1",
        provider_label="openai_compatible",
        transport=httpx.MockTransport(openai_handler),
    )
    o_raw = await local_qwen.analyze_images(
        [
            ImagePayload(content=mi_quang, content_type="image/jpeg", angle="top_down"),
            ImagePayload(content=pho_bo, content_type="image/jpeg", angle="side_45"),
        ]
    )
    o_enriched = enrich_analysis_with_nutrition(o_raw, foods)
    seen["openai_model_version"] = o_raw.food_items[0].model_version
    seen["openai_db_total_kcal"] = str(o_enriched.estimated_total_kcal)
    return seen


def main() -> None:
    settings = get_settings()
    runtime = inspect_ai_runtime(settings, repo_root=ROOT)
    print("=" * 80)
    print("CALOLENS — EXACT AI MODEL & NUTRITION DATA AUDIT")
    print("=" * 80)
    print(f"Active provider: {runtime['active']['provider']}")
    print(f"Active model_version: {runtime['active']['model_version']}")
    print(f"Configured: {runtime['active']['configured']}")
    print(f"Supports multi-angle: {runtime['active']['supports_multi_angle']}")
    print(f"Settings snapshot: {json.dumps(runtime['configured_settings'], ensure_ascii=False)}")
    installed = [k for k, v in runtime["local_runtime_packages"].items() if v]
    missing = [k for k, v in runtime["local_runtime_packages"].items() if not v]
    print(f"Installed ML packages in backend/.venv: {installed}")
    print(f"Not installed in backend/.venv: {missing}")
    print(f"Local model weight files found: {len(runtime['local_model_weights'])}")
    print(f"Legacy check (gemini-2.0-flash): {get_gemini_model_warning('gemini-2.0-flash')}")
    print(f"Legacy check (gemini-2.5-flash): {get_gemini_model_warning('gemini-2.5-flash')}")
    print(f"Runtime warnings ({len(runtime['warnings'])}):")
    for w in runtime["warnings"]:
        print(f"  - {w}")

    print()
    print("--- Atwater Consistency Audit (4P + 4C + 9F vs calories_kcal) ---")
    foods = list(json.loads(SEED_PATH.read_text(encoding="utf-8"))["foods"])
    flagged = _audit_seed_atwater(foods)
    print(f"Total foods audited: {len(foods)} | Flagged for review: {len(flagged)}")
    for item in flagged:
        print(
            f"  - {item['food_id']} ({item['name_vi']}): stated={item['stated_kcal']} "
            f"vs atwater={item['atwater_kcal']} (delta={item['delta_kcal']} / "
            f"{item['delta_pct']}%) [{item['status']}]"
        )

    print()
    print("--- Mock-Transport VLM Protocol Verification (NO live API call) ---")
    res = asyncio.run(_verify_vlm_adapters(foods))
    for k, v in res.items():
        print(f"  {k}: {v}")
    assert res["gemini_key_in_header"] is True
    assert res["gemini_key_in_query"] is False
    assert res["gemini_inline_images"] == 2
    assert res["gemini_stripped_hallucinated_kcal"] is True
    assert Decimal(res["gemini_db_total_kcal"]) == Decimal("692.1")
    print("  [PASS] Mock-transport assertions verified.")


if __name__ == "__main__":
    main()
