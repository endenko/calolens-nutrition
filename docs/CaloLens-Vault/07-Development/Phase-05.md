---
title: Phase 05 — Camera & Image Processing
status: implemented-partial-local
phase: phase-05
created: 2026-12-27
updated: 2026-12-27
tags:
  - development
  - phase-05
dependencies:
  - Phase-02
related_files:
  - backend/app/services/image_quality.py
  - apps/mobile/lib/features/camera/ai_camera_scanner_screen.dart
  - apps/mobile/lib/features/food_scanner/ai_processing_screen.dart
verification_status: partial
---

# Phase 05 — Camera & Image Processing

> **Trạng thái:** `implemented-partial-local` (`image_quality.py` & upload multi-angle backend pass pytest; camera UI đã bỏ stub rỗng, chờ Flutter SDK & thiết bị thật).

## 6 bước triển khai

- [x] 1. UI camera (10 modes, flash toggle, đổi camera trước/sau, hướng dẫn chụp).
- [x] 2. Màn hình chọn ảnh thư viện (chỉ đọc ảnh người dùng chọn).
- [x] 3. Màn hình crop/rotate placeholder (`image_editor_screen.dart`).
- [x] 4. Kiểm tra chất lượng ảnh backend (`JPEG`/`PNG`/`WebP`/`HEIC`, size, resolution).
- [x] 5. Upload an toàn + hỗ trợ `secondary_file` cho nhiều góc chụp.
- [x] 6. Màn hình AI Processing hiển thị đúng 7 giai đoạn thực tế (không fake %).
