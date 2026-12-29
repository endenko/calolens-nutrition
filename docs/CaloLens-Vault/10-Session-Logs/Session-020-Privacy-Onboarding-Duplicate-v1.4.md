---
title: Session 020 — CaloLens v1.4 (Privacy Policy /privacy, 3-Step Onboarding, Meal Duplicate & Notes, Full 10-Depth Offline Cache)
status: completed
phase: phase-12
created: 2026-12-29
updated: 2026-12-29
tags:
  - session-log
  - privacy-policy
  - onboarding
  - offline-pwa
  - vercel
dependencies:
  - Current-Progress
  - Session-019-Android-APK-AAB-v1.3
related_files:
  - deploy/cloudflare/assets/index.html
  - deploy/vercel/build_vercel.py
  - backend/tests/test_pwa_android_release.py
  - graphify-out/graph.json
verification_status: verified
---

# Session 020 — CaloLens v1.4

## Nâng cấp chính
1. **Trang Chính sách quyền riêng tư live (`/privacy`):**
   - Bắt buộc cho biểu mẫu **Google Play Console (CH Play)**: `https://calolens-v6.vercel.app/privacy` song ngữ Việt + English Data Safety summary (giải thích `localStorage`, camera/gallery theo thao tác người dùng, Open Food Facts ẩn danh, không quảng cáo/tracking, không huấn luyện AI trái phép, cách xóa dữ liệu, tuyên bố phi y tế).
2. **Onboarding tương tác 3 bước (`#onb-banner` + `#onb-bg`):**
   - Banner chào không chặn thao tác cho người dùng mới (`!state.onboarded`), mở modal 3 bước (giới thiệu tính năng, minh bạch AI/sai số, tùy chỉnh tên & preset mục tiêu nhanh, nút `Bỏ qua`). Có thể mở lại từ tab `Cá nhân`.
3. **8 Phím tắt nhanh trên `Trang chủ`:**
   - Mở rộng lưới 4×2 thêm `Mã vạch`, `Trước/Sau`, `Công thức`, `Ghi cân`.
4. **Nhân bản món ăn 1 chạm (`Ăn lại`) & Hiển thị ghi chú bữa ăn:**
   - Nút `#sh-dup` (`Ăn lại`) trong Bottom Sheet chỉnh sửa bữa ăn nhân bản món vào ngày hôm nay (`todayIso()`) kèm giờ hiện tại.
   - Hiển thị `📝 <ghi chú>` ngay trên dòng món ở cả `Trang chủ` và `Nhật ký`.
   - Polish `white-space:nowrap;flex-shrink:0;align-items:center` cho nút `Ăn lại` để nằm gọn 1 dòng.
5. **Offline Cache đầy đủ (`sw.js` `calolens-pwa-v14`):**
   - Cache trọn bộ `10/10` ảnh món Việt WebP + `10/10` bản đồ Depth Anything V2 + `3` icon PNG + `/privacy`.
6. **Bộ test mới:** `backend/tests/test_pwa_android_release.py` (kiểm tra kích thước icon PNG, manifest TWA, SHA-256 `assetlinks.json`, `/privacy`, 10 depth maps trong `sw.js`, cấu trúc chữ ký `CaloLens-v1.3.apk` & `.aab`).

## Kiểm thử
- **`pytest backend/tests -q` (`PYTHONPATH=.`):** **`83 passed, 1 warning in 14.49s`** (bao gồm `test_pwa_android_release.py`).
- **`ruff check`:** `All checks passed!`.
- **`verify_cloudflare_preview.py`:** `232/232` DOM IDs (`0` missing), `15/15` routes `200 OK`, `100%` parity.
- **Live Vercel v1.4 E2E (`verify_live_v14.mjs`):** `/health v1.4.0`, `/privacy` HTTP 200 (VI + EN Data Safety), `sw.js v14` cache đủ `10` depth maps, onboarding 3 bước lưu tên `'Minh'` + `2300 kcal`, `8` quick actions, note bữa ăn hiển thị trên Home, nút `Ăn lại` nhân bản `4 -> 5`, **`0` JS runtime errors**. Đã kiểm tra ảnh `v14_onboarding_step1.png`, `v14_edit_sheet_dup.png`, `v14_home_8quick_note.png`.
- **Graphify:** `2,217` nodes, `4,674` edges, `145` communities (`0` missing/dangling/collapsed edges, `2` self-loops).
