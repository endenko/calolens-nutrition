---
title: Session 028 — CaloLens v2.3 Deep Upgrade (Rotate/Crop 1:1, Dark Mode Fix, Circular 29/2023 OCR Fix, 89 Tests)
status: completed
phase: phase-12
created: 2026-12-29
updated: 2026-12-29
tags:
  - session-log
  - v2.3
  - ocr
  - image-transform
  - dark-mode
  - testing
dependencies:
  - Session-027-Upgrade-v2.2-AIHistory-Share-UI
related_files:
  - deploy/cloudflare/assets/index.html
  - deploy/vercel/build_vercel.py
  - backend/app/services/ocr_parser.py
  - backend/tests/test_v23_integrity.py
  - graphify-out/graph.json
verification_status: verified
---

# Session 028 — CaloLens v2.3.0

## Nâng cấp chuyên sâu đã triển khai

1. **Xoay ảnh 90° / Cắt vuông 1:1 / Khôi phục gốc trên Camera QC:** Thêm `_applyQcTransform()`, nút `#btn-qc-rot`, `#btn-qc-crop`, `#btn-qc-orig` chạy trực tiếp trên canvas, tự tính lại Pixel QC và đưa thẳng ảnh đã cắt/xoay vào AI `ONNX q4`.
2. **Sửa lỗi regex OCR nhãn dinh dưỡng Việt Nam (Thông tư 29/2023/TT-BYT) ở cả Python & Vercel JS:**
   - Bổ sung `Chất bột đường`, `Tổng carbohydrate`, `Chất béo tổng số`, `Chất xơ tổng số`, `Đường tổng số`.
   - **Phát hiện & sửa lỗi thật nhờ test mới:** regex `đường` trước đó bắt nhầm chữ `"đường"` bên trong `"Chất bột đường: 9,4 g"` khiến `sugar_g` ăn cắp số của `carbs_g`! Đã sửa bằng negative lookbehind `(?<!bột\s)đường` trên cả `ocr_parser.py` và `build_vercel.py`.
3. **Sửa tương phản Dark Mode:** Thay màu cứng `#B45309` / `#7C5200` trong `#ondevice-ai-out` và discrepancy delta bằng `var(--warn-text)`.
4. **Cải thiện điều khiển:** Nhấn **`Escape`** đóng mọi bottom sheet/modal; thêm nút **`✕` (`#angle-clear-btn`)** và `reader.onerror` cho ảnh góc nghiêng 45°.
5. **Bộ kiểm thử tự động mới `backend/tests/test_v23_integrity.py` (6 test):** kiểm chứng nhãn TT-BYT, `FOOD101_TO_VI` (`0` thiếu), DOM camera tĩnh trong `#cam-box`, tương phản Dark Mode, đồng bộ phiên bản `2.3.0` / `calolens-pwa-v23`, và ràng buộc catalog 170 món.

## Kết quả xác minh

- `ruff check`: `All checks passed!`.
- `pytest backend/tests -q`: **`89 passed, 1 warning`** (bao gồm 6 test mới).
- `verify_cloudflare_preview.py`: **`254/254` DOM IDs (`0` thiếu)**, `15/15` routes HTTP 200, `node --check` OK.
- Graphify: **`2,330` nodes, `4,786` edges, `157` communities**, `0` lỗi collapse/missing/dangling.
