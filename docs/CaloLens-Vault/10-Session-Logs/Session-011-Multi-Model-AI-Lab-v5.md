---
title: Session 011 — Multi-Model AI Lab v5, Hybrid Router & Visual Screenshot Audit
status: completed
phase: phase-12
created: 2026-12-28
updated: 2026-12-28
tags:
  - session-log
  - multi-model
  - grounding-dino
  - smolvlm2
  - food101
  - visual-audit
  - v5
dependencies:
  - Current-Progress
  - Session-010-HuggingFace-ViT-And-150-Foods
related_files:
  - ai/inference/multi_model_benchmark.py
  - ai/evaluation/multi_model_benchmark.json
  - backend/app/services/hybrid_router.py
  - backend/tests/test_hybrid_router.py
  - deploy/cloudflare/assets/index.html
  - deploy/cloudflare/build_worker.py
verification_status: verified
---

# Session 011 — Multi-Model AI Lab v5, Hybrid Router & Visual Screenshot Audit

## Mục tiêu
Kéo thêm nhiều dòng mô hình AI khác họ từ Hugging Face để **thử nghiệm thật & đối chiếu công bằng**, tích hợp `HybridFoodAnalysisRouter` vào backend, nâng cấp mạnh thẩm mỹ giao diện Frontend (**v5**), **tự kiểm thử toàn diện cả code lẫn ảnh chụp màn hình Edge thật**, và sửa sạch mọi lỗi phát hiện.

## Kết quả thực đo 4 dòng AI (đều `apache-2.0`, chạy thật trên CPU `torch 2.16.0+cpu`, `transformers 5.27.1`)
1. **`VietTung04/vit-l-16-food-classifier`** (~2.0s/ảnh): Đúng **3/3 (100%)** in-taxonomy; nhầm OOD `Cơm gà + Trà sữa` → `Xôi xéo (93.3%)` & bỏ sót Trà sữa.
2. **`nateraw/food` (Food-101 ViT-Base)** (**~170 ms/ảnh** — nhanh gấp ~11×): Bắt `Phở` **85.2%**, thiên vị đồ Âu (`Mì Quảng` → `ramen 98.7%`, `Cơm tấm` → `steak 68.0%`).
3. **`IDEA-Research/grounding-dino-tiny`** (~6.1–9.7s/ảnh): Bắt **9–12 bounding boxes thật/ảnh**; giải quyết mù đa món ở `com_ga_tra_sua.jpg` (bắt trúng `milk tea cup`, `herbs`, `cucumber`, `sauce bowl`, `rice`) và `mi_quang.jpg` (bắt `shrimp`, `egg`, `peanuts`, `pork`, `noodles`, `rice cracker`, `herbs`). Công khai false positive (`tomato` trên ớt đỏ, `milk tea cup` trên muỗng sứ trắng ở tô phở).
4. **`CreatorJarvis/FoodExtract-Vision-SmolVLM2-500M-fine-tune`** (~18–23s/ảnh): Trả dict dấu nháy đơn, **`food_items: []` rỗng cả 4 ảnh**, chấm sai `mi_quang.jpg` là `is_food: 0` → **loại khỏi production**.

## Lỗi giao diện & dữ liệu phát hiện qua chụp màn hình Edge thật (đã sửa 5/5)
1. Nhãn `"134 món"` / `"CaloLens v3"` còn sót ở header desktop & nút nhanh → đổi đồng bộ thành **`150 món`** / **`CaloLens v5`**.
2. Padding `.stage` ở `<540px` làm hẹp khung mobile → `@media (max-width: 539px) { .stage { padding: 0; gap: 0; } }`.
3. Chồng nhãn bounding box Grounding DINO & nút `"Ẩn BBox"` che `milk tea cup` → tách nút ra thanh tiêu đề riêng, chuẩn hóa & lọc trùng top-5 box rõ nét.
4. Hai ghim `Thịt heo · 60g` và `Đậu phộng · 15g` chạm nhau trên ảnh `Mì Quảng` → dịch tọa độ sạch sẽ (`[24, 60]` và `[62, 64]`).
5. **Pha loãng vi chất thiếu ngày** ở `Thống kê` (`Natri 1 mg / 7 ngày = 0,2 mg`) → chia đúng cho số ngày **thực sự có dữ liệu** và ghi nhãn rõ `(7n)` / `(4n)` / `(1n)`!

## Xác minh
- `pytest`: **67 passed, 1 warning in 10.94s**.
- `ruff check`: **All checks passed!**
- `scripts/verify_cloudflare_preview.py`: **15/15 routes 200 OK, 149/149 DOM IDs, 100% Python↔JS parity**.
- Live Cloudflare **v5**: `https://calolens-preview.endergaming134.workers.dev` (`version: 0.5.0`, `etag: 639b0f3d54bb555d5bc0143c383ac930d11b2a7094e8137c663b09f9d137ae66`), `/api/v1/ai/lab` verified, `node --check` PASS.

Liên kết: [[Current-Progress]] · [[Session-010-HuggingFace-ViT-And-150-Foods]]
