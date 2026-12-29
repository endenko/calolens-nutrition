---
title: Session 004 — Production & Research Upgrades
status: completed
phase: phase-12
created: 2026-12-27
updated: 2026-12-27
tags:
  - session-log
  - upgrades
dependencies:
  - Session-003-Audit-And-Fixes
related_files:
  - backend/app/services/image_quality.py
  - backend/app/services/daily_insights.py
  - backend/app/api/v1/admin.py
  - backend/app/middleware/security_headers.py
  - backend/app/data/vietnamese_foods_seed.json
  - apps/admin/index.html
  - ai/evaluation/benchmark_runner.py
  - datasets/validation/validate_manifest.py
verification_status: verified
---

# Session 004 — Production & Research Upgrades

- **Ngày:** 2026-12-27
- **Yêu cầu người dùng:** "Nâng cấp thêm thử đi ?"

## Các nâng cấp đã thực hiện

1. **Pillow pixel-level image QC & preprocessing:** Thêm `pillow>=11.0.0`, đo `mean_brightness`, `overexposed_ratio`, `sharpness_score` và hàm `preprocess_meal_image()` trong `backend/app/services/image_quality.py`.
2. **Mở rộng catalog lên 67 món ăn Việt Nam (đủ 16 nhóm mục 7.1):** Cập nhật `backend/app/data/vietnamese_foods_seed.json` (`0.2.0-pending-review`), giữ nguyên `null` cho dưỡng chất chưa xác minh.
3. **Daily Insights engine (`daily_insights.py`):** Nhận xét mô tả trung lập, không phán xét, gắn vào `GET /api/v1/nutrition/daily` và `GET /api/v1/statistics/summary`.
4. **Authentic Scan Stage Tracking:** Ghi nhận timestamp thực tế từng bước (`image_quality`, `food_detection`, `nutrition_lookup`, `clarification_generation`, `ready`, `confirmed`) qua `GET /api/v1/scans/{scan_id}/stages` (không fake %).
5. **Admin API, Model Registry, Audit Logs & Security Headers:** Thêm `backend/app/api/v1/admin.py` (fail-closed `X-Admin-Key`), `audit_logs` & `model_versions` trong `SQLiteStore`, và `SecurityHeadersMiddleware`.
6. **Web Admin Dashboard (`apps/admin/`):** Giao diện quản trị nhẹ (zero-build) mount sẵn tại `/admin` trên FastAPI.
7. **AI Research Benchmark Harness & Dataset Manifest Validator:** `ai/evaluation/benchmark_runner.py` (`mean ± std` theo seeds) và `datasets/validation/validate_manifest.py` (chặn data leakage theo `meal_id` & đường dẫn riêng tư).
8. **Nâng cấp 4 màn hình Flutter cốt lõi:** `HomeDashboardScreen` (Daily Insights + neutral mode toggle), `WeeklyStatisticsScreen` (`Tuần`/`Tháng` + macro %), `BarcodeScannerScreen` (tra cứu + fallback OCR), `DailyFoodDiaryScreen` (xóa bữa ăn thật).

Liên kết: [[Current-Progress]] · [[Development-Dashboard]] · [[Unit-Tests]]
