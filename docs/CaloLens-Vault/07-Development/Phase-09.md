---
title: Phase 09 — OCR & Barcode Scanner
status: completed-backend-verified
phase: phase-09
created: 2026-12-27
updated: 2026-12-27
tags:
  - development
  - phase-09
dependencies:
  - Phase-04
  - Phase-05
related_files:
  - backend/app/services/ocr_parser.py
  - backend/app/services/barcode_service.py
  - apps/mobile/lib/features/nutrition_ocr/nutrition_label_ocr_screen.dart
  - apps/mobile/lib/features/barcode/barcode_scanner_screen.dart
verification_status: verified
---

# Phase 09 — OCR & Barcode Scanner

> **Trạng thái:** `completed-backend-verified` (OCR parser Việt–Anh + Barcode check-digit/OFF/404 fallback pass pytest; chờ tích hợp camera OCR/barcode native sau khi cài Flutter SDK).

## 6 bước triển khai

- [x] 1. Parser OCR Việt–Anh (giữ text gốc, hỗ trợ kiểm duyệt thủ công).
- [x] 2. Dựng lại cấu trúc bảng dinh dưỡng & cảnh báo lệch kJ/kcal và macros.
- [x] 3. Phân biệt rõ `per_100g`, `per_100ml`, `per_serving`, `per_package`.
- [x] 4. Kiểm tra check-digit barcode (`EAN-13`, `EAN-8`, `UPC-A`, `UPC-E`).
- [x] 5. Cache local + Open Food Facts + fallback `404` trung thực (không bịa số liệu).
- [x] 6. Giao diện kiểm duyệt & chỉnh sửa OCR kết nối `/api/v1/ocr/nutrition-label`.
