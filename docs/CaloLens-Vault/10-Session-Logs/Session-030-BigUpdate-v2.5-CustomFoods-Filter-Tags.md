---
title: Session 030 — CaloLens v2.5 Big Feature Update (Custom Foods Library, Diary Search, Favorites Strip, Search Sort, Nutrition Tags, Water Insights & Stray Button Fix)
status: completed
phase: phase-12
created: 2026-12-30
updated: 2026-12-30
tags:
  - session-log
  - v2.5
  - custom-foods
  - diary
  - stats
  - search
dependencies:
  - Session-029-Upgrade-v2.4-BarcodeCache-Water-MacroBar
related_files:
  - deploy/cloudflare/assets/index.html
  - deploy/vercel/build_vercel.py
  - backend/tests/test_v25_features.py
  - README.md
  - graphify-out/graph.json
verification_status: verified
---

# Session 030 — CaloLens v2.5.0

## Các nâng cấp lớn đã triển khai

1. **Sửa lỗi nút `−50 / −10 / +10 / +50` bị chèn nhầm vào `#tab-stats`:** khóa chặt bằng test hồi quy trong `test_v25_features.py`.
2. **Thư viện món cá nhân đã lưu (`state.customFoods`, tối đa 30 món):** checkbox `Lưu vào thư viện món cá nhân` ngay trong biểu mẫu Nhập thủ công / OCR, cho phép dùng lại 1 chạm qua Bottom Sheet (`_custom_per100`) hoặc xóa nhanh.
3. **Lọc món trực tiếp trong Nhật ký (`#diary-search-inp`):** tìm không dấu qua `_normVi` trên cả tên món lẫn ghi chú.
4. **Dải `❤️ Món yêu thích (1 chạm)` trên Trang chủ (`#home-fav-wrap`).**
5. **Thống kê Nước TB & Ngày Cao/Thấp nhất (`#st-water-insights`)** tính tất định trên đúng số ngày thực có dữ liệu.
6. **Bộ sắp xếp `170` món (`#search-sort`):** Mặc định / `Calo ↑` / `Calo ↓` / `Đạm ↓` / `Ít đường`.
7. **Thẻ mô tả dinh dưỡng phi y tế (`#sh-tags` trong Bottom Sheet):** `Giàu đạm ≥15g`, `Giàu xơ ≥5g`, `Natri cao ≥600mg`, `Đường cao ≥15g` (chỉ hiển thị khi giá trị khác `null`).
8. **Cập nhật `README.md`, `build_vercel.py` (`2.5.0` / `calolens-pwa-v25`) và `test_v25_features.py` (`4` test mới).**
