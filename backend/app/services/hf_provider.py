"""Hugging Face Hub integration behind CaloLens's FoodRecognitionProvider interface.

Integrates real pretrained Hugging Face food classification models directly into the
backend pipeline (NOT an isolated one-off script):
- Primary Vietnamese model: `VietTung04/vit-l-16-food-classifier` (Apache-2.0, 38 VN dishes)
- Optional international fallback: `nateraw/food` (Apache-2.0, 101 Food-101 classes)

Supports two official Hugging Face execution modes behind one clean provider:
1. `huggingface` (local `transformers` `AutoImageProcessor` + `AutoModelForImageClassification`,
   with automatic CUDA fp16 on RTX GPUs or CPU fp32 fallback)
2. `hf_inference` (Hugging Face Inference Router API using `Authorization: Bearer <HF_TOKEN>`)

Honesty & Deterministic Nutrition Invariants:
- Never invents calories or macronutrients; maps predicted class -> CaloLens `food_id` ->
  `nutrition_calculator.py` (Decimal arithmetic) + `vietnamese_foods_seed.json`.
- A single-dish ViT classifier cannot measure depth/grams, so every prediction explicitly sets
  `portion_uncertainty="high"`, `estimation_method="hf_classifier_serving_prior"`, and uses
  documented `[low_g, high_g]` bounds from `portion_estimator.py`.
- Sets `is_partial_result=True` whenever top-1 probability < 0.55 or top1-top2 margin < 0.20,
  and attaches Vietnamese clarification questions automatically.
"""

from __future__ import annotations

import asyncio
import io
import json
import threading
import time
import unicodedata
from pathlib import Path
from typing import Any
from uuid import uuid4

import httpx
from fastapi import status
from PIL import Image

from app.core.errors import AppError
from app.schemas.analysis import (
    FoodAnalysisResponse,
    FoodItemPrediction,
)
from app.services.ai_provider import FoodRecognitionProvider, ImagePayload
from app.services.portion_estimator import estimate_by_serving_prior

DEFAULT_HF_VIET_MODEL = "VietTung04/vit-l-16-food-classifier"
DEFAULT_HF_FALLBACK_MODEL = "nateraw/food"
DEFAULT_HF_INFERENCE_BASE_URL = "https://router.huggingface.co/hf-inference/models"

_LABEL_MAP_PATH = Path(__file__).resolve().parents[1] / "data" / "hf_viet_label_map.json"


def _load_viet_hf_label_map() -> dict[str, tuple[str, str]]:
    data = json.loads(_LABEL_MAP_PATH.read_text(encoding="utf-8"))
    return {k: (v[0], v[1]) for k, v in data["labels"].items()}


# Single-source-of-truth 38/38 label mapping for VietTung04/vit-l-16-food-classifier
VIET_HF_LABEL_MAP: dict[str, tuple[str, str]] = _load_viet_hf_label_map()

# Selected high-overlap Food-101 international mappings (nateraw/food)
FOOD101_LABEL_MAP: dict[str, tuple[str, str]] = {
    "pizza": ("Pizza", "vn_pizza"),
    "hamburger": ("Hamburger bò", "vn_hamburger_bo"),
    "french fries": ("Khoai tây chiên", "vn_khoai_tay_chien"),
    "fried rice": ("Cơm chiên", "vn_com_chien"),
    "pho": ("Phở bò", "vn_pho_bo"),
    "spring rolls": ("Chả giò / Nem rán", "vn_cha_gio"),
    "fried chicken": ("Gà rán", "vn_ga_ran"),
    "grilled chicken": ("Gà nướng", "vn_ga_nuong"),
    "pork chop": ("Sườn nướng", "vn_suon_nuong"),
    "ramen": ("Mì ăn liền", "vn_mi_an_lien"),
}


def normalize_hf_label(label: str) -> str:
    """Normalize Vietnamese/English Hugging Face id2label strings for deterministic lookup."""
    text = str(label or "").replace("_", " ").replace("-", " ")
    text = text.replace("đ", "d").replace("Đ", "D")
    text = "".join(
        ch for ch in unicodedata.normalize("NFD", text) if unicodedata.category(ch) != "Mn"
    )
    return " ".join(text.lower().strip().split())


def map_hf_label_to_catalog(label: str) -> tuple[str, str | None]:
    """Map an HF predicted class label to (display_name_vi, matched_food_id | None)."""
    norm = normalize_hf_label(label)
    if norm in VIET_HF_LABEL_MAP:
        return VIET_HF_LABEL_MAP[norm]
    if norm in FOOD101_LABEL_MAP:
        return FOOD101_LABEL_MAP[norm]
    return (label.replace("_", " ").strip(), None)


def build_analysis_from_hf_predictions(
    predictions: list[dict[str, Any]],
    *,
    model_version: str,
    mode: str = "multi_food",
    inference_ms: float | None = None,
) -> FoodAnalysisResponse:
    """Convert raw Hugging Face top-K predictions into a grounded FoodAnalysisResponse.

    Strictly avoids fabricating calories: downstream `enrich_analysis_with_nutrition()` computes
    all calories & macronutrients deterministically from the matched catalog record.
    """
    if not predictions:
        return FoodAnalysisResponse(
            analysis_id=f"scan_{uuid4().hex[:12]}",
            status="needs_confirmation",
            dish_name=None,
            food_items=[],
            is_partial_result=True,
        )

    cleaned = sorted(
        [
            {"label": str(p.get("label", "")), "score": float(p.get("score", 0.0))}
            for p in predictions
            if p.get("label")
        ],
        key=lambda x: x["score"],
        reverse=True,
    )
    if not cleaned:
        return FoodAnalysisResponse(
            analysis_id=f"scan_{uuid4().hex[:12]}",
            status="needs_confirmation",
            dish_name=None,
            food_items=[],
            is_partial_result=True,
        )

    top1 = cleaned[0]
    top2_score = cleaned[1]["score"] if len(cleaned) >= 2 else 0.0
    margin = top1["score"] - top2_score
    low_conf = top1["score"] < 0.55 or (len(cleaned) >= 2 and margin < 0.20)
    is_partial = low_conf or (mode == "multi_food")

    name_vi, food_id = map_hf_label_to_catalog(top1["label"])
    prior = estimate_by_serving_prior(name_vi)
    alternatives = [
        f"{map_hf_label_to_catalog(p['label'])[0]} ({round(p['score'] * 100, 1)}%)"
        for p in cleaned[1:5]
    ]

    item = FoodItemPrediction(
        id=f"hf_{uuid4().hex[:8]}",
        name=name_vi,
        matched_food_id=food_id,
        estimated_weight_g=prior.estimated_weight_g,
        weight_range_g=(prior.lower_weight_g, prior.upper_weight_g),
        recognition_confidence=round(max(0.0, min(1.0, top1["score"])), 4),
        portion_uncertainty="high",
        estimation_method="hf_classifier_serving_prior",
        alternative_names=alternatives,
        model_version=model_version,
        user_confirmed=False,
    )

    notes: list[str] = [
        f"Hugging Face classifier: {model_version}",
        "Mô hình phân loại toàn ảnh (1 món chính) — nếu ảnh có nhiều món, hãy bổ sung món còn lại.",
    ]
    if inference_ms is not None:
        notes.append(f"Thời gian suy luận: {round(inference_ms, 1)} ms")
    if low_conf:
        notes.append(
            f"Độ tự tin thấp hoặc sát nhau (top1={round(top1['score']*100, 1)}%, "
            f"chênh top2={round(margin*100, 1)}%) — vui lòng xác nhận lại tên món."
        )

    return FoodAnalysisResponse(
        analysis_id=f"scan_{uuid4().hex[:12]}",
        status="needs_confirmation",
        dish_name=name_vi,
        food_items=[item],
        is_partial_result=is_partial,
        notes=notes,
    )


class HuggingFaceLocalProvider(FoodRecognitionProvider):
    """Runs Hugging Face `AutoImageProcessor` + `AutoModelForImageClassification` locally."""

    def __init__(
        self,
        *,
        model_id: str = DEFAULT_HF_VIET_MODEL,
        device: str = "auto",
        use_fp16: bool = True,
        top_k: int = 5,
        hf_token: str | None = None,
    ) -> None:
        self._model_id = model_id
        self._requested_device = device
        self._use_fp16 = use_fp16
        self._top_k = max(1, min(10, top_k))
        self._hf_token = hf_token
        self._lock = threading.Lock()
        self._processor: Any = None
        self._model: Any = None
        self._resolved_device: str | None = None

    @property
    def provider_name(self) -> str:
        return "huggingface"

    @property
    def model_version(self) -> str:
        return self._model_id

    def _ensure_loaded(self) -> None:
        if self._model is not None and self._processor is not None:
            return
        with self._lock:
            if self._model is not None and self._processor is not None:
                return
            try:
                import torch
                from transformers import AutoImageProcessor, AutoModelForImageClassification
            except ImportError as exc:
                raise AppError(
                    code="HF_RUNTIME_MISSING",
                    message=(
                        "Chưa cài runtime Hugging Face (torch, transformers, safetensors) "
                        "trong môi trường backend. Cài bằng: `uv pip install -e .[hf]`."
                    ),
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                ) from exc

            if self._requested_device == "auto":
                dev = "cuda" if torch.cuda.is_available() else "cpu"
            else:
                dev = self._requested_device

            kwargs: dict[str, Any] = {}
            if self._hf_token:
                kwargs["token"] = self._hf_token

            processor = AutoImageProcessor.from_pretrained(self._model_id, **kwargs)
            model = AutoModelForImageClassification.from_pretrained(self._model_id, **kwargs)
            model.eval()
            if dev == "cuda" and self._use_fp16:
                model = model.half()
            model.to(dev)

            self._processor = processor
            self._model = model
            self._resolved_device = dev

    def _predict_sync(self, image_bytes: bytes) -> tuple[list[dict[str, Any]], float]:
        import torch

        self._ensure_loaded()
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        t0 = time.perf_counter()
        inputs = self._processor(images=img, return_tensors="pt")
        if self._resolved_device == "cuda":
            inputs = {
                k: v.to("cuda", dtype=torch.float16 if self._use_fp16 else torch.float32)
                for k, v in inputs.items()
            }
        else:
            inputs = {k: v.to(self._resolved_device) for k, v in inputs.items()}
        with torch.no_grad():
            outputs = self._model(**inputs)
            probs = torch.softmax(outputs.logits[0].float(), dim=-1)
        k = min(self._top_k, probs.shape[0])
        values, indices = torch.topk(probs, k=k)
        id2label = getattr(self._model.config, "id2label", {})
        preds = [
            {
                "label": str(id2label.get(int(idx), id2label.get(str(int(idx)), str(int(idx))))),
                "score": float(val),
            }
            for val, idx in zip(values.tolist(), indices.tolist(), strict=True)
        ]
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return preds, elapsed_ms

    async def analyze_image(
        self,
        image: ImagePayload,
        *,
        locale: str = "vi-VN",
        mode: str = "multi_food",
    ) -> FoodAnalysisResponse:
        preds, elapsed_ms = await asyncio.to_thread(self._predict_sync, image.content)
        return build_analysis_from_hf_predictions(
            preds,
            model_version=self._model_id,
            mode=mode,
            inference_ms=elapsed_ms,
        )


class HuggingFaceInferenceProvider(FoodRecognitionProvider):
    """Calls Hugging Face Inference Router API (`Authorization: Bearer <HF_TOKEN>`)."""

    def __init__(
        self,
        api_token: str,
        *,
        model_id: str = DEFAULT_HF_VIET_MODEL,
        base_url: str = DEFAULT_HF_INFERENCE_BASE_URL,
        timeout: float = 30.0,
        top_k: int = 5,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._api_token = api_token
        self._model_id = model_id
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._top_k = max(1, min(10, top_k))
        self._transport = transport

    @property
    def provider_name(self) -> str:
        return "hf_inference"

    @property
    def model_version(self) -> str:
        return self._model_id

    async def analyze_image(
        self,
        image: ImagePayload,
        *,
        locale: str = "vi-VN",
        mode: str = "multi_food",
    ) -> FoodAnalysisResponse:
        url = f"{self._base_url}/{self._model_id}"
        headers = {
            "Authorization": f"Bearer {self._api_token}",
            "Content-Type": image.content_type or "image/jpeg",
        }
        t0 = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=self._timeout, transport=self._transport) as c:
                resp = await c.post(url, headers=headers, content=image.content)
                resp.raise_for_status()
                body = resp.json()
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
        except httpx.TimeoutException as exc:
            raise AppError(
                code="AI_TIMEOUT",
                message="Hugging Face Inference API request timed out.",
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            ) from exc
        except httpx.HTTPStatusError as exc:
            code_int = exc.response.status_code
            if code_int == 429:
                raise AppError(
                    code="AI_RATE_LIMITED",
                    message="Hugging Face Inference API rate limit exceeded; retry shortly.",
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                ) from exc
            if code_int == 503:
                raise AppError(
                    code="HF_MODEL_LOADING",
                    message="Hugging Face model is warming up; please retry in ~20 seconds.",
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                ) from exc
            raise AppError(
                code="AI_INFERENCE_FAILED",
                message=f"Hugging Face Inference API returned HTTP {code_int}.",
                status_code=status.HTTP_502_BAD_GATEWAY,
            ) from exc
        except Exception as exc:
            raise AppError(
                code="AI_INFERENCE_FAILED",
                message="Hugging Face Inference API failed or returned invalid JSON.",
                status_code=status.HTTP_502_BAD_GATEWAY,
            ) from exc

        if not isinstance(body, list):
            raise AppError(
                code="AI_INFERENCE_FAILED",
                message="Unexpected response payload from Hugging Face Inference API.",
                status_code=status.HTTP_502_BAD_GATEWAY,
            )
        return build_analysis_from_hf_predictions(
            body[: self._top_k],
            model_version=self._model_id,
            mode=mode,
            inference_ms=elapsed_ms,
        )
