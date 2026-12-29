---
title: Session 014 — CaloLens v8 (10 Real WebP Photos, 10 Depth V2 Maps & Live Open Food Facts Barcode)
status: completed
phase: phase-12
created: 2026-12-28
updated: 2026-12-28
tags:
  - session-log
  - barcode
  - open-food-facts
  - depth-estimation
  - vercel
dependencies:
  - Current-Progress
  - Session-013-Catalog-170-PieceCount-v7
related_files:
  - backend/app/services/barcode_lookup.py
  - backend/tests/test_barcode_lookup.py
  - ai/inference/generate_all_10_webps_and_depths.py
  - ai/evaluation/depth_10_photos.json
  - deploy/vercel/build_vercel.py
  - deploy/cloudflare/assets/index.html
verification_status: verified
---

# Session 014 — CaloLens v8

## Nâng cấp đã triển khai & xác minh live
1. **10 ảnh món Việt `.webp` thật + 10 bản đồ độ sâu Depth Anything V2 thật (`20/20` assets trên Vercel Edge CDN):** `ai/inference/generate_all_10_webps_and_depths.py` sinh thêm 6 bộ RGB WebP + Depth V2 (`banh_mi_caphe`, `banh_xeo`, `bun_bo_hue`, `bun_dau_mam_tom`, `goi_cuon`, `trai_cay_nhiet_doi`), gộp thành `ai/evaluation/depth_10_photos.json`.
2. **Tra cứu mã vạch thật qua Open Food Facts API v2 (miễn phí, zero API key):**
   - Backend service: `backend/app/services/barcode_lookup.py` + `backend/tests/test_barcode_lookup.py` (kiểm tra checksum GS1 EAN-8/UPC-A/EAN-13/GTIN-14, đổi `salt_100g → sodium_mg`, giữ nguyên `None`/`null` cho vi chất thiếu, `is_estimate: false`).
   - Vercel Serverless endpoint: `GET /api/v1/barcode/:code` (live verified: **Mì Hảo Hảo `8934563138165` → `454.5 kcal/100g`**, **Nutella `3017620422003` → `200 OK`**, checksum sai `8934563138164` → `400`).
   - UI chip mới **`║▌ Mã vạch`**: ô nhập EAN-13, nút **quét camera `BarcodeDetector`**, 4 nút test live (`Hảo Hảo`, `CHIN-SU`, `Nutella`, `Coca-Cola`), chỉnh gram trực tiếp và lưu nhật ký 1 chạm.
3. **Quét mẫu (`4 → 10` món) & AI Lab (`4 → 10` ảnh thật):** tích hợp câu hỏi **`item_count`** ngay trong giao diện (`Gỏi cuốn`: bấm `4 cuốn` nhảy live từ `100 → 400 kcal`, cộng nước chấm `= 435 kcal`!). AI Lab kéo **split-slider RGB ↔ Depth V2** trực tiếp trên cả 10 món và hiển thị box scoped `text_labels` của Grounding DINO.

## Kiểm thử
- **Live Vercel (`https://calolens-v6.vercel.app`, `v0.8.0`):** `20/20` WebP `200 OK` & khớp byte-for-byte `RIFF/WEBP`; `/api/v1/sample-scans` (`10` món); `/api/v1/ai/lab` (`10` ảnh); barcode live PASS; `0` JS runtime error; đã kiểm tra 4 ảnh Edge CDP (`v8_barcode_haohao.png`, `v8_demo_goicuon_4rolls.png`, `v8_ailab_bundau_split.png`, `v8_ailab_banhmi_bbox.png`).
- **`pytest backend/tests -q`:** **`78 passed, 1 warning in 13.42s`**
- **`ruff check`:** **`All checks passed!`**
- **Graphify:** đã cập nhật (`graphify-out/`).
