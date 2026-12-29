---
title: Session 026 — CaloLens v2.1 Real Phone Root-Cause Fixes & Live ONNX q4 Verification
status: completed
phase: phase-12
created: 2026-12-29
updated: 2026-12-29
tags:
  - session-log
  - v2.1
  - onnx
  - camera
  - barcode
  - verification
dependencies:
  - Session-025-PhoneRootCauseFix-ONNX-NetworkFirst-v2.0
related_files:
  - deploy/cloudflare/assets/index.html
  - deploy/vercel/build_vercel.py
  - backend/app/data/vietnamese_foods_seed.json
  - graphify-out/graph.json
verification_status: verified
---

# Session 026 — CaloLens v2.1.0 (Phone Root-Cause Fixes & Real ONNX q4)

## Tóm tắt lỗi thực tế đã phát hiện & sửa triệt để

1. **Camera DOM bị phá hủy sau lần chụp đầu (`#cam-live-video` = `null`):** `processImageFile()` và `resetCameraBox()` ghi đè `innerHTML` của `#cam-box`. Đã giữ cố định `#cam-live-video`, `#qc-img`, `#cam-placeholder` và ẩn/hiện sạch sẽ (kể cả trong `startLiveCamera()`).
2. **Model AI ONNX `q8` quá nặng (`89 MB`, kẹt >89.5s):** Chuyển sang **`onnx/model_q4.onnx` (`57.6 MB`)**, bổ sung `crossOriginIsolated` fallback (`numThreads = 1`), thanh tiến trình MB thật (hỗ trợ cả khi thiếu `content-length`), nút **Hủy** (`_aiRunToken`), và sửa tham số `{ top_k: 3 }` + `.slice(0, 3)`.
3. **8/30 ID sai trong `FOOD101_TO_VI`:** Đã sửa và kiểm chứng tự động **`28/28` ID hợp lệ** trong `vietnamese_foods_seed.json` (`0` thiếu); các món quốc tế không có bản tương đương (`hot_dog`, `donuts`, `ice_cream`, `sushi`) giữ `null` + nút `Tìm 170 món`.
4. **Rò rỉ camera mã vạch (`zxingControls` & `bcStream`):** Gom hàm `stopBarcodeCamera()` gọi khi đổi tab (`switchTab`) và đổi chế độ quét (`setScanMode`), đồng thời reset nhãn nút `#bc-cam-btn`.
5. **Thiếu bắt lỗi file hỏng/HEIC:** Thêm `reader.onerror`, `imgEl.onerror`, và `try/catch` quanh `runPixelQC`.
6. **Đồng bộ `v2.1.0` & Service Worker:** `calolens-pwa-v21` (network-first cho `/`, `/privacy`, `/manifest.webmanifest`, `/api/`) và `no-cache, no-store, must-revalidate`.

## Kết quả kiểm thử thực tế trên `https://calolens-v6.vercel.app`

- **Phở bò (cold start):** `12.0s–14.6s` → **`pho` `86.2%` (`Phở bò`)**, `ramen` `13.8%` (`Mì Quảng`), `peking_duck` `0.0%` (`Thịt vịt`).
- **Cơm tấm (warm cached):** `3.0s` (`2,046 ms`) → **`pork_chop` `47.2%` (`Sườn nướng`)**, `steak` `18.4%`, `filet_mignon` `17.7%`.
- **Cơm gà (warm cached):** `2.1s` (`1,553 ms`) → `grilled_salmon` `36.0%` (`Cá hấp` — giới hạn trung thực của 101 lớp Food-101 với món Việt).
- **Barcode API Hảo Hảo (`8934563138165`):** trả dữ liệu thật Open Food Facts (`454.5 kcal/100g`, `2662.3 mg Na`).
- **OCR (`noodle_kj`):** `339.4 kcal`, `7.8g P`, `1494.9 mg Na` + cảnh báo quy đổi kJ & muối.
- **Before/After:** `345 g` (`638.3 kcal`). **Recipe:** `533,2 kcal/phần`.
- **Static & Unit Checks:** `verify_cloudflare_preview.py` **`247/247` DOM IDs (`0` thiếu)**, `15/15` routes HTTP 200; `ruff` `All checks passed!`; `pytest` **`83 passed, 1 warning`**; `verify_live_v21.mjs` **`0` JS errors**.
- **Graphify:** `2,308` nodes, `4,758` edges, `147` communities, `0` lỗi collapse/missing/dangling.
- **Serena MCP:** Đã cập nhật memory `current_status_and_limitations` (thay thế bản cũ ngày `2026-12-27`).
