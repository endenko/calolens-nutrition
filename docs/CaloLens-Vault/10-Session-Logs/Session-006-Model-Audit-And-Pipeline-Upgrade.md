---
title: Session 006 — Exact AI Model Audit & VLM Pipeline Upgrade
status: completed
phase: phase-12
created: 2026-12-27
updated: 2026-12-27
tags:
  - session-log
  - ai-pipeline
  - model-audit
dependencies:
  - Session-005-Food-Discrepancy-Test
related_files:
  - backend/app/core/config.py
  - backend/app/services/ai_provider.py
  - backend/app/services/vlm_providers.py
  - backend/app/api/v1/analysis.py
  - backend/app/services/nutrition_calculator.py
  - backend/app/main.py
  - scripts/audit_models_and_nutrition.py
  - backend/tests/test_vlm_pipeline_upgrade.py
verification_status: verified
---

# Session 006 — Exact AI Model Audit & VLM Pipeline Upgrade

- **Ngày:** 2026-12-27
- **Yêu cầu người dùng:** *"Nâng cấp lên thử xem như nào, cũng như kiểm chính xác mô hình xử lý là gì và làm kỹ càng cho tôi lại cái đi."*

## Phát hiện kiểm toán mô hình thực tế

- **Mô hình đang chạy thực tế:** **`unconfigured` (`model_version: "none"`)** — chưa có `.env`, chưa có `GEMINI_API_KEY` / `OPENAI_API_KEY`, chưa có endpoint `openai_compatible`. Gọi `POST /api/v1/scans` trả `HTTP 503 AI_PROVIDER_UNCONFIGURED`.
- **Trọng số mô hình local:** **`0`** file (`.pt`, `.pth`, `.onnx`, `.engine`, `.tflite`, `.safetensors`).
- **Phần cứng & thư viện local:** GPU **NVIDIA GeForce RTX 2050 (4096 MiB)**; chưa cài `ollama`, chưa cài `torch`/`ultralytics`/`transformers`/`onnxruntime`/`easyocr`/`paddleocr` trong `backend/.venv` (chỉ có `PIL`). Python hệ thống có `cv2`, `numpy`, `PIL`.
- **Lỗi cấu hình mô hình cũ nghiêm trọng:** `GeminiVisionProvider` mặc định dùng **`gemini-2.0-flash`** (đã bị Google ngừng hoạt động — shut down theo `gemini-api-docs`); `gemini-2.5-flash` cũng đã deprecated và tự động chuyển hướng sang `gemini-3.5-flash-lite` từ 01/12/2026.

## Các nâng cấp kỹ thuật đã triển khai

1. **Cập nhật mặc định mô hình & cấu hình (`config.py`, `.env.example`, `vlm_providers.py`):**
   - `GEMINI_MODEL` mặc định **`gemini-3.5-flash-lite`** (tuỳ chọn độ chính xác cao hơn: `gemini-3.8-flash`).
   - Gửi API key qua header **`x-goog-api-key`** thay vì query string `?key=`.
   - Bổ sung `OPENAI_MODEL` (`gpt-4o-mini`), `OPENAI_BASE_URL`, và chế độ **`openai_compatible`** cho Qwen-VL / vLLM / Ollama tự host.
   - Bổ sung `AI_TEMPERATURE=0.1`, `AI_PREPROCESS_MAX_SIDE_PX=1280`, hàm cảnh báo model cũ (`get_gemini_model_warning`).
2. **An toàn đầu ra & xử lý lỗi rõ ràng (`vlm_providers.py`):**
   - `_sanitize_vlm_payload()` tự động **xóa bỏ mọi trường calo (`calories_kcal`, `estimated_total_kcal`, `estimated_range_kcal`) do LLM tự sinh** để ép backend tính hoàn toàn bằng `Decimal` từ CSDL.
   - Tách mã lỗi `429 → AI_RATE_LIMITED`, `Timeout → AI_TIMEOUT (504)`, `HTTP/JSON error → AI_INFERENCE_FAILED (502)`.
3. **Nối đúng luồng ảnh đa góc & tiền xử lý (`ai_provider.py`, `analysis.py`, `main.py`):**
   - Bổ sung `analyze_images()` hỗ trợ truyền cả ảnh **top-down + ảnh góc nghiêng 45°** tới Gemini/OpenAI/local VLM (trước đây `secondary_file` bị bỏ rơi!).
   - Gọi `preprocess_meal_image()` (xoay EXIF, resize `≤ 1280px`, JPEG q85) trước khi gửi VLM.
   - Sửa lỗi `_list_all_foods()` đọc đúng chữ ký `(chunk, total)` thay vì cắt ở `100` món.
   - Ghi nhận `provider`, `model_version`, `images`, `preprocessed`, `multi_angle_sent` trong bản ghi scan và stage `food_detection`.
   - Thêm endpoint **`GET /api/v1/models/status`** và bổ sung `ai_model_version` vào **`GET /ready`**.
4. **Kiểm định Atwater (`nutrition_calculator.py`):**
   - Thêm `audit_atwater_consistency()` đối chiếu `4P + 4C + 9F` với `calories_kcal`.
   - Chạy thực tế trên toàn bộ **78** bản ghi seed: **0 bản ghi lệch vượt ngưỡng** (`±15 kcal` hoặc `±12%`).

## Kiểm thử & Xác minh

- `scripts/audit_models_and_nutrition.py`: **[PASS]** (mock-transport xác minh `gemini-3.5-flash-lite`, `x-goog-api-key`, 2 ảnh đa góc, xóa calo LLM bịa, `gemini_db_total_kcal=692.1`, local `qwen2.5-vl-7b` `297.0`).
- `pytest backend/tests -q`: **49 passed, 1 warning in 3.22s**.
- `ruff check`: **All checks passed!**
- Graphify: **1,849 nodes, 3,833 edges, 122 communities** (`0` lỗi missing/dangling/collapsed).

Liên kết: [[Current-Progress]] · [[Session-005-Food-Discrepancy-Test]] · [[AI-Architecture]] · [[Food-Analysis-API]]
