---
title: Session 024 — Deep Pre-APK Audit & Fixing 7 Native Flutter Endpoint / Offline Bugs
status: completed
phase: phase-12
created: 2026-12-29
updated: 2026-12-29
tags:
  - session-log
  - flutter
  - pre-apk-audit
  - offline-first
dependencies:
  - Current-Progress
  - Session-023-Native-Flutter-Offline-Bundle
related_files:
  - scripts/audit_flutter_pre_apk.py
  - scripts/build_native_flutter_apk.ps1
  - apps/mobile/pubspec.yaml
  - apps/mobile/lib/core/storage/local_meal_store.dart
  - apps/mobile/lib/features/barcode/barcode_scanner_screen.dart
  - apps/mobile/lib/features/nutrition_ocr/nutrition_label_ocr_screen.dart
  - apps/mobile/lib/features/meal_diary/daily_food_diary_screen.dart
  - apps/mobile/lib/features/statistics/weekly_statistics_screen.dart
  - apps/mobile/lib/features/assistant/ai_nutrition_assistant_screen.dart
  - apps/mobile/lib/features/recipes/recipe_analyzer_screen.dart
  - apps/mobile/lib/features/settings/data_export_account_screen.dart
verification_status: reviewed
---

# Session 024 — Kiểm toán sâu toàn bộ 65 file Dart trước khi build APK thật

## 7 lỗi nghiêm trọng đã phát hiện và sửa triệt để
1. **`barcode_scanner_screen.dart`:** gọi sai `/barcodes/$code` & `data['product']['product_name']` (lỗi `404` trên Vercel) → đổi sang `/barcode/$code`, đọc chuẩn `data['name']` + `nutrients_per_100g`, thêm nút **Lưu vào nhật ký**.
2. **`nutrition_label_ocr_screen.dart`:** gọi sai `/ocr/nutrition-label` (`raw_ocr_text`) → đổi sang `/nutrition/ocr-parse` (`raw_text`), đọc `calories_kcal`, `basis_unit`, `sodium_mg`, thêm nút **Lưu vào nhật ký**.
3. **`daily_food_diary_screen.dart`:** phụ thuộc `GET /meals` không tồn tại trên Vercel → nối thẳng vào `LocalMealStore` (offline 100%, xóa món thật, nút `+` thêm từ 170 món).
4. **`weekly_statistics_screen.dart`:** phụ thuộc `GET /statistics/summary` → tính trực tiếp từ `LocalMealStore` (không ép ngày trống thành `0 kcal`, biểu đồ `fl_chart` `7/30` ngày, tỷ lệ Đạm/Carb/Béo).
5. **`ai_nutrition_assistant_screen.dart`:** phụ thuộc `POST /assistant/query` → trả lời deterministic từ `LocalMealStore` + `OfflineFoodCatalog` (protein hôm nay, top giàu đạm, món calo cao nhất, tra cứu calo theo tên).
6. **`recipe_analyzer_screen.dart`:** phụ thuộc `POST /recipes` & lệch key `per_serving` vs `per_serving_nutrients` → tính dinh dưỡng mỗi khẩu phần offline bằng `OfflineFoodCatalog`, lưu thẳng vào `LocalMealStore`, sửa đúng key `'per_serving_nutrients'`.
7. **`data_export_account_screen.dart`:** phụ thuộc `/account/export` & `DELETE /account` → thêm `LocalMealStore.exportAll()` và `clearAll()` chạy 100% cục bộ.

## Cải tiến build APK Android
- `apps/mobile/pubspec.yaml`: nới `intl: ">=0.19.0 <0.21.0"` tương thích Flutter 3.24–3.38+.
- `scripts/build_native_flutter_apk.ps1`: tự vá `AndroidManifest.xml` thêm quyền `INTERNET`, `CAMERA`, `READ_MEDIA_IMAGES`, đổi nhãn `CaloLens`, và copy icon PNG thật (`icon-512.png`, `icon-192.png`) vào `mipmap-xxxhdpi` / `mipmap-xxhdpi`.
- `scripts/audit_flutter_pre_apk.py`: quét tự động toàn bộ `65` file Dart (imports, routes, braces, Flutter 3.x APIs, hardcoded localhost, secrets).

## Xác nhận trung thực
- Đã kiểm tra lại: `65` file Dart, **`0` missing packages**, **`0` broken relative imports**, **`32/32` GoRouter routes khớp**, **`0` secrets**, **`0` mismatch braces/parens**.
- *(2 cảnh báo `styleFrom(primary/onPrimary)` từ regex là false positive vì nằm trong `ColorScheme.light(...)`, không phải `styleFrom(...)` — đã xác nhận bằng mắt ở `app_theme.dart`.)*
- Vẫn cần **mở Docker Desktop** hoặc **cài Flutter SDK** hoặc **chạy `gh auth refresh -s workflow`** để biên dịch ra file `.apk` Flutter thật (~30–55 MB) và chạy `flutter analyze` / `flutter test`.
