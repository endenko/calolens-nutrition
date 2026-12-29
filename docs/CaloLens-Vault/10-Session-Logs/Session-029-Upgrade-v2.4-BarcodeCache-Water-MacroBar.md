---
title: Session 029 — CaloLens v2.4 Upgrade (Offline Barcode Cache, Custom Water Input, Sheet Macro Bar & Gram Deltas)
status: completed
phase: phase-12
created: 2026-12-30
updated: 2026-12-30
tags:
  - session-log
  - v2.4
  - barcode-cache
  - offline
  - water
  - ux
dependencies:
  - Session-028-DeepUpgrade-v2.3-RotateCrop-OCR-TTBYT
related_files:
  - deploy/cloudflare/assets/index.html
  - deploy/vercel/build_vercel.py
  - backend/tests/test_v23_integrity.py
  - backend/tests/test_v24_features.py
  - graphify-out/graph.json
verification_status: verified
---

# Session 029 — CaloLens v2.4.0

## Nâng cấp đã triển khai

1. **Cache mã vạch ngoại tuyến (`barcodeCache`, tối đa 30 sản phẩm Open Food Facts thật):**
   - Mỗi lần tra cứu online thành công tự động lưu vào `state.barcodeCache` kèm timestamp `_cached_at`.
   - Khi mất mạng hoặc lỗi API, tự phục vụ bản lưu kèm huy hiệu `📦 Đang dùng cache ngoại tuyến`.
   - Hiển thị tối đa 6 chip mã vạch gần đây (`#bc-recent-wrap`) để mở lại 1 chạm + nút **`Xóa cache`**.
2. **Nhập lượng nước tùy chỉnh (`#water-custom-inp` + `#btn-water-custom`):** ghi nhanh bình 330/350/700/1000 ml (giới hạn an toàn 10–5000 ml).
3. **Thanh tỷ lệ năng lượng Macro (`#sh-macro-bar`, Atwater 4/4/9) & nút chỉnh nhanh `−50 / −10 / +10 / +50` trong Bottom Sheet:** chỉ hiển thị thanh % khi có ít nhất 1 giá trị macro khác `null` (không ép thiếu về `0`).
4. **Kiểm thử tự động `backend/tests/test_v24_features.py` (3 test) & nâng `test_version_parity_current()` linh hoạt theo phiên bản.**
5. **Đồng bộ `2.4.0` / `calolens-pwa-v24`.**
