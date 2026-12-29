---
title: Session 023 — Native Flutter App Offline Upgrade (Bundled 170 Foods, 10 WebP Photos, Icons, LocalMealStore & HTTPS API)
status: completed
phase: phase-12
created: 2026-12-29
updated: 2026-12-29
tags:
  - session-log
  - flutter
  - android
  - offline-first
dependencies:
  - Current-Progress
  - Session-022-OfflineEngine-LiveCam-DayPlan-v1.6
related_files:
  - apps/mobile/pubspec.yaml
  - apps/mobile/lib/core/config/app_config.dart
  - apps/mobile/lib/core/storage/offline_food_catalog.dart
  - apps/mobile/lib/core/storage/local_meal_store.dart
  - apps/mobile/lib/features/nutrition/food_search_screen.dart
  - apps/mobile/lib/features/dashboard/home_dashboard_screen.dart
  - scripts/build_native_flutter_apk.ps1
verification_status: reviewed
---

# Session 023 — Nâng cấp Native Flutter (`apps/mobile/`) sẵn sàng biên dịch APK thật (~30–55 MB)

## Phát hiện trung thực trước nâng cấp
- `apps/mobile/assets/images/` & `assets/icons/` chỉ chứa `.gitkeep` (chưa có dữ liệu thật).
- `apps/mobile/assets/data/` chưa tồn tại (`vietnamese_foods_seed.json` chưa được đóng gói vào app).
- `app_config.dart` trỏ `http://10.0.2.2:8000/api/v1` (localhost emulator, không chạy được trên điện thoại thật).
- `FoodSearchScreen` & `HomeDashboardScreen` phụ thuộc hoàn toàn mạng; khi ngoại tuyến chỉ hiện lỗi.

## Nâng cấp đã thực hiện
1. **Đóng gói tài nguyên thật ngay trong `apps/mobile/assets/`:**
   - `assets/data/vietnamese_foods_seed.json` (`170,564 B` — đủ **170 món Việt / 16 nhóm**).
   - `assets/images/*.webp` (`10` ảnh món Việt thật).
   - `assets/icons/icon-192.png`, `icon-512.png`, `icon-512-maskable.png`.
   - Khai báo `assets/data/` và thêm `shared_preferences: ^2.3.3` trong `pubspec.yaml`.
2. **Sửa `app_config.dart`:** đổi mặc định `apiBaseUrl` sang HTTPS live **`https://calolens-v6.vercel.app/api/v1`**.
3. **Thêm Offline-first Storage Engine bằng Dart:**
   - `apps/mobile/lib/core/storage/offline_food_catalog.dart`: đọc JSON đóng gói, tìm kiếm có/không dấu giữ phân biệt đồng âm `bò`/`bơ`, scale dinh dưỡng giữ nguyên `null`.
   - `apps/mobile/lib/core/storage/local_meal_store.dart`: lưu bền nhật ký bữa ăn và lượng nước ngay trên máy bằng `SharedPreferences`.
4. **Nâng cấp UI màn hình chính:**
   - `FoodSearchScreen`: tìm 170 món Việt **100% offline**, chip lọc 16 nhóm món, chạm mở Bottom Sheet chỉnh khẩu phần (`10–600 g`), chọn buổi ăn và **Lưu vào nhật ký** trực tiếp.
   - `HomeDashboardScreen`: đọc thẳng từ `LocalMealStore`, tính tổng calo/macro thật, nút `+250 ml nước` lưu trực tiếp trên máy, không còn banner lỗi đỏ khi ngoại tuyến.
5. **Script tự build APK Flutter gốc:** `scripts/build_native_flutter_apk.ps1` (hỗ trợ cả Flutter SDK cục bộ lẫn Docker `ghcr.io/cirruslabs/flutter:stable`).

## Trạng thái biên dịch APK Flutter thật (báo cáo trung thực)
- Máy hiện **chưa cài Flutter SDK / Android SDK / Java** và **Docker Desktop đang tắt**, còn token `gh` thiếu scope `workflow` nên **chưa thể tự biên dịch ra file `.apk` Flutter gốc (~30–55 MB)** trong phiên này.
- Mã nguồn Dart mới chưa được chạy `flutter analyze` / `flutter test` thực tế do thiếu Flutter SDK (đã kiểm tra cấu trúc tĩnh trong `pytest` backend).
- **Để xuất ra APK gốc Flutter thật**, chọn 1 trong 3 cách:
  1. Mở **Docker Desktop** rồi chạy `powershell -ExecutionPolicy Bypass -File scripts/build_native_flutter_apk.ps1`.
  2. Cài Flutter SDK rồi chạy script trên.
  3. Chạy `gh auth refresh -s workflow`, đẩy repo lên GitHub và chạy `.github/workflows/build_flutter_apk.yml`.
