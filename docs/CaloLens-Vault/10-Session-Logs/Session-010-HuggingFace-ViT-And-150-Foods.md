---
title: Session 010 — Hugging Face ViT-L-16 Integration, 150 Foods & Real Benchmark
status: completed
phase: phase-12
created: 2026-12-28
updated: 2026-12-28
tags:
  - session-log
  - hugging-face
  - benchmark
  - catalog-150
  - v4
dependencies:
  - Current-Progress
  - Session-009-Mobile-App-v3-Upgrade
related_files:
  - backend/app/services/hf_provider.py
  - backend/app/data/hf_viet_label_map.json
  - backend/app/data/vietnamese_foods_seed.json
  - backend/app/services/portion_estimator.py
  - backend/app/services/vietnamese_search.py
  - ai/inference/hf_food_classifier.py
  - ai/evaluation/hf_viet_food_benchmark.json
  - backend/tests/test_hf_provider.py
verification_status: verified
---

# Session 010 — Hugging Face ViT-L-16 Integration, 150 Foods & Real Benchmark

## Mục tiêu
Tích hợp trực tiếp mô hình **Hugging Face** vào đúng kiến trúc backend/research/UI của **CaloLens** (không dùng script rời rạc), mở rộng catalog để phủ **100% nhãn món Việt** của mô hình, chạy suy luận thực tế trên 4 ảnh mẫu và đẩy bản **v4** lên Cloudflare Workers.

## Đã hoàn thành
1. **Lựa chọn mô hình Hugging Face đã xác minh qua Hub API:**
   - Primary: **`VietTung04/vit-l-16-food-classifier`** (`google/vit-large-patch16-384`, `apache-2.0`, 38 món Việt, `model.safetensors`, public, `gated=False`).
   - Fallback quốc tế: **`nateraw/food`** (`Food-101`, `apache-2.0`, 101 lớp, `1,503` downloads).
2. **Mở rộng catalog `134 → 150 món` (`schema_version: 0.6.0`):**
   - Thêm 16 đặc sản vùng miền (`Bánh giò`, `Bún mắm`, `Nem chua`, `Bánh đúc`, `Bánh pía`, `Bánh khọt`, `Bánh căn`, `Bánh tét`, `Cháo lòng`, `Bánh cu đơ`, `Nem nướng`, `Bánh mì cay Hải Phòng`, `Cơm cháy chà bông`, `Bò bía`, `Bánh đậu xanh`, `Bánh đa cua Hải Phòng`) → phủ **38/38 (100%)** lớp của `VietTung04/vit-l-16-food-classifier`.
   - 150/150 đạt kiểm định Atwater; vi chất chưa xác minh giữ `null`.
3. **Tích hợp Hugging Face chính thức vào FastAPI (`backend/app/services/hf_provider.py`):**
   - Single-source-of-truth label map: `backend/app/data/hf_viet_label_map.json`.
   - Hai chế độ dưới `FoodRecognitionProvider`: `huggingface` (local `transformers` `AutoImageProcessor` + `AutoModelForImageClassification`, auto CUDA fp16 / CPU fp32) và `hf_inference` (Hugging Face Router API với `Authorization: Bearer <HF_TOKEN>`).
   - Không bịa calo: mọi phép tính đi qua `nutrition_calculator.py` (`Decimal`) + `portion_estimator.py`, gắn `portion_uncertainty="high"`, `estimation_method="hf_classifier_serving_prior"`, cờ `is_partial_result` khi độ tự tin thấp/cận biên.
4. **Sửa 2 lỗi thực tế do kiểm thử & chạy model thật phát hiện:**
   - **`portion_estimator.py`:** Sắp xếp khóa từ dài nhất → ngắn nhất & bổ sung priors cho 16 món mới (trước đó `"Cơm tấm sườn trứng"` khớp nhầm `"cơm"` 180g → 333 kcal; sau khi sửa = **400g → 740.0 kcal**!).
   - **`vietnamese_search.py` & Worker JS:** Đưa exact diacritic match (`name_vi=120`, `alias=112`) lên trên unaccented match (`100`) để hết va chạm **`Cơm cháy`** vs **`Cơm chay`**.
5. **Chạy benchmark thực tế (`ai/.venv`, `torch 2.16.0+cpu`, `transformers 5.27.1`):**
   - `com_tam_suon_trung.jpg` → **`Com tam` 99.7%** (`2075.4 ms`, `740.0 kcal`).
   - `mi_quang.jpg` → **`Mi quang` 99.5%** (`1876.3 ms`, `500.0 kcal`).
   - `pho_bo.jpg` → **`Pho` 64.3%** vs `Bún bò Huế 34.8%` (`1875.0 ms`, `440.0 kcal`).
   - `com_ga_tra_sua.jpg` → **Ngoài 38 lớp (OOD)**: nhận nhầm `Xoi xeo` 93.3% & bỏ sót `Trà sữa`.
6. **Tests, lint & live deploy v4:**
   - `pytest`: **64 passed, 1 warning in 11.37s**; `ruff`: **All checks passed!**
   - Live Cloudflare **v4** (`https://calolens-preview.endergaming134.workers.dev`, `version: 0.4.0`, `etag: f3cf2eea4e1842bdad453051a9db86705b11f972d7f4af8d39d2ac53053f8559`): tab **`🤗 Hugging Face`**, API `GET /api/v1/hf/benchmark`, **150 món / 16 nhóm**.

Liên kết: [[Current-Progress]] · [[Next-Actions]] · [[Session-009-Mobile-App-v3-Upgrade]]
