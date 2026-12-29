---
title: Session 016 — CaloLens v1.0 (Before/After Meal Comparison & Bilingual Label OCR)
status: completed
phase: phase-12
created: 2026-12-28
updated: 2026-12-28
tags:
  - session-log
  - before-after
  - ocr
  - milestone-v1
  - vercel
dependencies:
  - Current-Progress
  - Session-015-RecipeBuilder-Holdout-v9
related_files:
  - deploy/cloudflare/assets/index.html
  - deploy/vercel/build_vercel.py
  - backend/app/services/ocr_parser.py
  - backend/app/services/before_after.py
  - backend/tests/test_ocr_before_after_v10.py
verification_status: verified
---

# Session 016 — CaloLens v1.0

## Nâng cấp chính (mốc v1.0 — phủ đầy đủ các chế độ cốt lõi Master Prompt 5.2)
1. **`🍽️ Trước/Sau` (`#scan-pane-beforeafter` + `POST /api/v1/nutrition/before-after`):**
   - Port chuẩn xác logic từ `backend/app/services/before_after.py`: đối chiếu 2 ảnh Trước/Sau ăn, trừ phần bỏ lại (`% còn lại`) và phần không ăn được (xương/vỏ/nước thừa), cảnh báo bất thường khi `remaining > initial`, 2 mẫu sẵn (*Cơm tấm*, *Phở bò*), lưu đúng phần đã ăn vào nhật ký.
2. **`🧾 OCR / Nhãn` (`#scan-pane-manual` + `POST /api/v1/nutrition/ocr-parse`):**
   - Port chuẩn xác logic song ngữ Việt/Anh từ `backend/app/services/ocr_parser.py`: phân biệt `per_100g`/`per_100ml`/`per_serving`/`per_package`, hỗ trợ dấu phẩy thập phân tiếng Việt, đổi `kJ → kcal (÷ 4.184)`, `muối → natri (× 393.4)`, kiểm tra Atwater, giữ nguyên `null` khi thiếu vi chất, tích hợp tải lười **`tesseract.js@5`** chạy OCR ảnh ngay trên máy khi người dùng chọn ảnh nhãn.
3. **Unit test parity mới:** `backend/tests/test_ocr_before_after_v10.py`.
4. **Deploy CaloLens v1.0 live:** `https://calolens-v6.vercel.app` (`version 1.0.0`, `schema 0.7.0`, `sw.js` `calolens-pwa-v10`).

## Kiểm thử
- **Live Vercel v1.0 E2E (`verify_live_v10.mjs`):** `/health v1.0.0`, OCR `1420 kJ → 339.4 kcal` & `Salt 3.8 g → 1494.9 mg Na` (`fiber/sugar = null`), Before/After `400 - max(0, 80 - 25) = 345 g` (khớp 100% `calculate_consumed_portion` trong Python), phát hiện bất thường `350 > 300`, auto-fill `mn-kcal=339.4`, `0` JS error. Đã kiểm tra ảnh `v10_before_after.png` & `v10_ocr_label.png`.
- **`verify_cloudflare_preview.py`:** `198/198` DOM IDs, `15/15` routes `200 OK`, `100%` parity.
- **`ruff check`:** `All checks passed!`.
- **Graphify:** đã cập nhật (`graphify-out/`).
