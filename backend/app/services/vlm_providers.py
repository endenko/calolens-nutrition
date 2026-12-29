"""Vision Language Model provider implementations behind FoodRecognitionProvider.

Security & Honesty Rules:
- API keys are read strictly on the backend from Settings and NEVER sent in URL query strings.
- When no provider key/endpoint is configured, raises HTTP 503 (never fabricates predictions).
- All provider JSON outputs are stripped of LLM-invented calories and validated with Pydantic.
"""

from __future__ import annotations

import base64
import importlib.util
import json
from pathlib import Path
from typing import Any
from uuid import uuid4

import httpx
from fastapi import status

from app.core.config import Settings
from app.core.errors import AppError
from app.schemas.analysis import FoodAnalysisResponse
from app.services.ai_provider import FoodRecognitionProvider, ImagePayload

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
DEFAULT_OPENAI_MODEL = "gpt-4o-mini"
DEFAULT_OPENAI_BASE_URL = "https://api.openai.com/v1"

# Official Gemini API lifecycle status verified against gemini-api-docs (Dec 2026)
_GEMINI_MODEL_WARNINGS: dict[str, str] = {
    "gemini-2.0-flash": (
        "gemini-2.0-flash đã bị Google ngừng hoạt động (shut down). "
        "Hãy đổi sang gemini-3.5-flash-lite hoặc gemini-3.8-flash."
    ),
    "gemini-2.0-flash-001": (
        "gemini-2.0-flash-001 đã bị Google ngừng hoạt động (shut down). "
        "Hãy đổi sang gemini-3.5-flash-lite hoặc gemini-3.8-flash."
    ),
    "gemini-2.0-flash-exp": (
        "gemini-2.0-flash-exp đã bị Google ngừng hoạt động (shut down). "
        "Hãy đổi sang gemini-3.5-flash-lite hoặc gemini-3.8-flash."
    ),
    "gemini-2.5-flash": (
        "gemini-2.5-flash đã deprecated (từ 01/12/2026 tự động chuyển hướng sang "
        "gemini-3.5-flash-lite). Nên cấu hình trực tiếp gemini-3.5-flash-lite."
    ),
}

_LOCAL_ML_PACKAGES = (
    "torch",
    "torchvision",
    "ultralytics",
    "transformers",
    "huggingface_hub",
    "safetensors",
    "timm",
    "onnxruntime",
    "cv2",
    "numpy",
    "PIL",
    "easyocr",
    "paddleocr",
)

_WEIGHT_EXTENSIONS = frozenset({".pt", ".pth", ".onnx", ".engine", ".tflite", ".safetensors"})

_SYSTEM_PROMPT = (
    "You are CaloLens, a food recognition assistant specializing in Vietnamese cuisine. "
    "Analyze the meal photograph(s) and return ONLY valid JSON matching FoodAnalysisResponse: "
    "{analysis_id, status: 'needs_confirmation', meal_type, dish_name, food_items: "
    "[{id, name, estimated_weight_g, weight_range_g: [low, high], recognition_confidence, "
    "portion_uncertainty, estimation_method: 'visual_serving_prior'}], "
    "is_partial_result, clarification_questions}. "
    "Rules: "
    "1. Use specific Vietnamese component names when separating a dish (e.g., 'Sợi mì Quảng', "
    "'Nước dùng mì Quảng', 'Cơm nấu nước luộc gà', 'Đậu phộng rang', 'Bánh tráng nướng'). "
    "2. Do NOT include a composite dish record alongside its separate components; "
    "independent drinks/fruits (e.g., 'Trà sữa') MUST still be listed separately. "
    "3. Do NOT output or invent calories_kcal, estimated_total_kcal, or estimated_range_kcal; "
    "the backend computes calories deterministically from the nutrition database. "
    "4. Provide honest [low, high] weight_range_g bounds enclosing estimated_weight_g. "
    "5. If multiple angles are provided, use the side/45° view to refine height/portion bounds."
)


class UnconfiguredFoodRecognitionProvider(FoodRecognitionProvider):
    """Fail-closed default provider when no VLM API key is configured."""

    @property
    def provider_name(self) -> str:
        return "unconfigured"

    @property
    def model_version(self) -> str:
        return "none"

    async def analyze_image(
        self,
        image: ImagePayload,
        *,
        locale: str = "vi-VN",
        mode: str = "multi_food",
    ) -> FoodAnalysisResponse:
        raise AppError(
            code="AI_PROVIDER_UNCONFIGURED",
            message=(
                "No Vision Language Model API key is configured on the backend. "
                "Set GEMINI_API_KEY, OPENAI_API_KEY, or AI_VLM_PROVIDER=openai_compatible "
                "(with OPENAI_BASE_URL) in `.env`, or use manual food entry."
            ),
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        )


def _extract_json_block(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = [ln for ln in cleaned.splitlines() if not ln.strip().startswith("```")]
        cleaned = "\n".join(lines).strip()
    return dict(json.loads(cleaned))


def _sanitize_vlm_payload(
    parsed: dict[str, Any],
    *,
    model_version: str,
    multi_angle: bool,
) -> FoodAnalysisResponse:
    """Strip any LLM-invented calorie values and validate strictly via Pydantic."""
    parsed.setdefault("analysis_id", f"scan_{uuid4().hex[:12]}")
    parsed["status"] = "needs_confirmation"
    # Deterministic engine on backend MUST compute calories from database records.
    parsed.pop("estimated_total_kcal", None)
    parsed.pop("estimated_range_kcal", None)

    for item in parsed.get("food_items", []):
        if isinstance(item, dict):
            item.pop("calories_kcal", None)
            item["model_version"] = model_version
            item["user_confirmed"] = False
            if multi_angle and item.get("estimation_method") in (None, "visual_serving_prior"):
                item["estimation_method"] = "multi_angle"

    return FoodAnalysisResponse(**parsed)


def _map_http_error(provider_label: str, exc: Exception) -> AppError:
    if isinstance(exc, httpx.TimeoutException):
        return AppError(
            code="AI_TIMEOUT",
            message=f"{provider_label} vision request timed out.",
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
        )
    if isinstance(exc, httpx.HTTPStatusError):
        code_int = exc.response.status_code
        if code_int == 429:
            return AppError(
                code="AI_RATE_LIMITED",
                message=f"{provider_label} rate limit exceeded; retry shortly.",
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        return AppError(
            code="AI_INFERENCE_FAILED",
            message=f"{provider_label} vision endpoint returned HTTP {code_int}.",
            status_code=status.HTTP_502_BAD_GATEWAY,
        )
    return AppError(
        code="AI_INFERENCE_FAILED",
        message=f"{provider_label} vision inference failed or returned invalid JSON.",
        status_code=status.HTTP_502_BAD_GATEWAY,
    )


class GeminiVisionProvider(FoodRecognitionProvider):
    """Google Gemini multimodal adapter using REST API with `x-goog-api-key` header."""

    def __init__(
        self,
        api_key: str,
        *,
        model: str = DEFAULT_GEMINI_MODEL,
        timeout: float = 30.0,
        temperature: float = 0.1,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._api_key = api_key
        self._model = model
        self._timeout = timeout
        self._temperature = temperature
        self._transport = transport

    @property
    def provider_name(self) -> str:
        return "gemini"

    @property
    def model_version(self) -> str:
        return self._model

    @property
    def supports_multi_angle(self) -> bool:
        return True

    async def analyze_image(
        self,
        image: ImagePayload,
        *,
        locale: str = "vi-VN",
        mode: str = "multi_food",
    ) -> FoodAnalysisResponse:
        return await self.analyze_images([image], locale=locale, mode=mode)

    async def analyze_images(
        self,
        images: list[ImagePayload],
        *,
        locale: str = "vi-VN",
        mode: str = "multi_food",
    ) -> FoodAnalysisResponse:
        if not images:
            raise ValueError("At least one ImagePayload is required.")
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self._model}:generateContent"
        )
        parts: list[dict[str, Any]] = [
            {
                "text": (
                    f"{_SYSTEM_PROMPT}\nLocale: {locale}. Mode: {mode}. "
                    f"Image count: {len(images)}."
                )
            }
        ]
        for idx, img in enumerate(images, start=1):
            label = "primary_top_down" if idx == 1 else f"secondary_angle_{idx - 1}"
            parts.append({"text": f"View {idx} ({label}):"})
            parts.append(
                {
                    "inline_data": {
                        "mime_type": img.content_type,
                        "data": base64.b64encode(img.content).decode("ascii"),
                    }
                }
            )
        payload = {
            "contents": [{"parts": parts}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "temperature": self._temperature,
            },
        }
        headers = {"x-goog-api-key": self._api_key}
        try:
            async with httpx.AsyncClient(timeout=self._timeout, transport=self._transport) as c:
                resp = await c.post(url, headers=headers, json=payload)
                resp.raise_for_status()
                body = resp.json()
            raw_text = body["candidates"][0]["content"]["parts"][0]["text"]
            parsed = _extract_json_block(raw_text)
            return _sanitize_vlm_payload(
                parsed,
                model_version=self._model,
                multi_angle=len(images) >= 2,
            )
        except Exception as exc:
            raise _map_http_error("Gemini", exc) from exc


class OpenAIVisionProvider(FoodRecognitionProvider):
    """OpenAI & OpenAI-compatible vision adapter (OpenAI, Qwen-VL, vLLM, Ollama)."""

    def __init__(
        self,
        api_key: str | None,
        *,
        model: str = DEFAULT_OPENAI_MODEL,
        base_url: str = DEFAULT_OPENAI_BASE_URL,
        provider_label: str = "openai",
        timeout: float = 30.0,
        temperature: float = 0.1,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._api_key = api_key
        self._model = model
        self._base_url = base_url.rstrip("/")
        self._provider_label = provider_label
        self._timeout = timeout
        self._temperature = temperature
        self._transport = transport

    @property
    def provider_name(self) -> str:
        return self._provider_label

    @property
    def model_version(self) -> str:
        return self._model

    @property
    def supports_multi_angle(self) -> bool:
        return True

    async def analyze_image(
        self,
        image: ImagePayload,
        *,
        locale: str = "vi-VN",
        mode: str = "multi_food",
    ) -> FoodAnalysisResponse:
        return await self.analyze_images([image], locale=locale, mode=mode)

    async def analyze_images(
        self,
        images: list[ImagePayload],
        *,
        locale: str = "vi-VN",
        mode: str = "multi_food",
    ) -> FoodAnalysisResponse:
        if not images:
            raise ValueError("At least one ImagePayload is required.")
        content: list[dict[str, Any]] = [
            {
                "type": "text",
                "text": (
                    f"Locale: {locale}. Mode: {mode}. Image count: {len(images)}. "
                    "Return ONLY valid JSON."
                ),
            }
        ]
        for img in images:
            b64 = base64.b64encode(img.content).decode("ascii")
            content.append(
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:{img.content_type};base64,{b64}"},
                }
            )
        payload = {
            "model": self._model,
            "temperature": self._temperature,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": content},
            ],
        }
        headers: dict[str, str] = {}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        endpoint = f"{self._base_url}/chat/completions"
        try:
            async with httpx.AsyncClient(timeout=self._timeout, transport=self._transport) as c:
                resp = await c.post(endpoint, headers=headers, json=payload)
                resp.raise_for_status()
                body = resp.json()
            raw_text = body["choices"][0]["message"]["content"]
            parsed = _extract_json_block(raw_text)
            return _sanitize_vlm_payload(
                parsed,
                model_version=self._model,
                multi_angle=len(images) >= 2,
            )
        except Exception as exc:
            raise _map_http_error(self._provider_label.capitalize(), exc) from exc


def get_recognition_provider(settings: Settings) -> FoodRecognitionProvider:
    """Resolve the configured AI provider (Hugging Face / Gemini / OpenAI) or fail closed."""
    from app.services.hf_provider import (
        HuggingFaceInferenceProvider,
        HuggingFaceLocalProvider,
    )

    preferred = settings.ai_vlm_provider.lower()
    timeout = float(settings.ai_request_timeout_seconds)
    temperature = settings.ai_temperature

    if preferred in {"huggingface", "hf_local"}:
        return HuggingFaceLocalProvider(
            model_id=settings.hf_model_id,
            device=settings.hf_device,
            use_fp16=settings.hf_use_fp16,
            top_k=settings.hf_top_k,
            hf_token=settings.hf_token,
        )
    if preferred in {"hf_inference", "huggingface_api"}:
        if settings.hf_token:
            return HuggingFaceInferenceProvider(
                settings.hf_token,
                model_id=settings.hf_model_id,
                base_url=settings.hf_inference_base_url,
                timeout=timeout,
                top_k=settings.hf_top_k,
            )
        return UnconfiguredFoodRecognitionProvider()
    if preferred == "openai_compatible" and settings.openai_base_url:
        return OpenAIVisionProvider(
            settings.openai_api_key,
            model=settings.openai_model,
            base_url=settings.openai_base_url,
            provider_label="openai_compatible",
            timeout=timeout,
            temperature=temperature,
        )
    if preferred == "gemini" and settings.gemini_api_key:
        return GeminiVisionProvider(
            settings.gemini_api_key,
            model=settings.gemini_model,
            timeout=timeout,
            temperature=temperature,
        )
    if preferred == "openai" and settings.openai_api_key:
        return OpenAIVisionProvider(
            settings.openai_api_key,
            model=settings.openai_model,
            base_url=settings.openai_base_url,
            timeout=timeout,
            temperature=temperature,
        )
    if settings.gemini_api_key:
        return GeminiVisionProvider(
            settings.gemini_api_key,
            model=settings.gemini_model,
            timeout=timeout,
            temperature=temperature,
        )
    if settings.openai_api_key:
        return OpenAIVisionProvider(
            settings.openai_api_key,
            model=settings.openai_model,
            base_url=settings.openai_base_url,
            timeout=timeout,
            temperature=temperature,
        )
    return UnconfiguredFoodRecognitionProvider()


def get_gemini_model_warning(model: str) -> str | None:
    """Return a deprecation/shutdown warning if a known legacy Gemini model is selected."""
    return _GEMINI_MODEL_WARNINGS.get(model.strip().lower())


def discover_local_model_weights(search_root: Path | None = None) -> list[str]:
    """List local model weight files inside the repository (excluding venv/.git)."""
    root = search_root or Path(__file__).resolve().parents[3]
    skip_dirs = {".git", ".venv", "node_modules", "__pycache__", "build", ".dart_tool"}
    found: list[str] = []
    if not root.exists():
        return found
    for path in root.rglob("*"):
        if any(part in skip_dirs for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() in _WEIGHT_EXTENSIONS:
            try:
                found.append(str(path.relative_to(root)))
            except ValueError:
                found.append(str(path))
    return sorted(found)


def inspect_ai_runtime(settings: Settings, *, repo_root: Path | None = None) -> dict[str, Any]:
    """Return safe, non-secret diagnostics of active AI models, packages, and local weights."""
    provider = get_recognition_provider(settings)
    warnings: list[str] = []
    if provider.provider_name == "gemini":
        warn = get_gemini_model_warning(settings.gemini_model)
        if warn:
            warnings.append(warn)
    elif provider.provider_name == "unconfigured":
        warnings.append(
            "Chưa cấu hình API key VLM (GEMINI_API_KEY / OPENAI_API_KEY) hoặc endpoint "
            "openai_compatible; /api/v1/scans sẽ fail-closed với HTTP 503."
        )

    packages = {pkg: bool(importlib.util.find_spec(pkg)) for pkg in _LOCAL_ML_PACKAGES}
    weights = discover_local_model_weights(repo_root)
    if not weights:
        warnings.append(
            "Không tìm thấy trọng số mô hình local (*.pt, *.pth, *.onnx, *.safetensors); "
            "YOLO/SAM/Depth hiện ở trạng thái kiến trúc nghiên cứu (chưa train/tải weights)."
        )

    return {
        "active": provider.describe_model(),
        "configured_settings": {
            "ai_vlm_provider": settings.ai_vlm_provider,
            "gemini_key_set": bool(settings.gemini_api_key),
            "gemini_model": settings.gemini_model,
            "openai_key_set": bool(settings.openai_api_key),
            "openai_model": settings.openai_model,
            "openai_base_url": settings.openai_base_url,
            "hf_token_set": bool(settings.hf_token),
            "hf_model_id": settings.hf_model_id,
            "hf_fallback_model_id": settings.hf_fallback_model_id,
            "hf_device": settings.hf_device,
            "hf_top_k": settings.hf_top_k,
            "temperature": settings.ai_temperature,
            "preprocess_max_side_px": settings.ai_preprocess_max_side_px,
        },
        "local_runtime_packages": packages,
        "local_model_weights": weights,
        "warnings": warnings,
    }
