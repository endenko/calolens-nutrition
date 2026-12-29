---
title: Phase 04 — Nutrition Database
status: completed
phase: phase-04
created: 2026-12-27
updated: 2026-12-27
tags:
  - development
  - phase-04
dependencies:
  - Phase-03
related_files:
  - backend/app/services/nutrition_calculator.py
  - backend/app/services/vietnamese_search.py
  - backend/app/services/external_nutrition.py
  - backend/app/data/vietnamese_foods_seed.json
  - backend/app/api/v1/food.py
  - backend/app/api/v1/nutrition.py
verification_status: verified
---

# Phase 04 — Nutrition Database

> **Trạng thái:** `completed` (kiểm thử backend & `Decimal` engine `PASS`).

## 6 bước triển khai

- [x] 1. Chốt chuẩn dữ liệu thực phẩm (bảo toàn `None`/`NULL` cho dưỡng chất thiếu).
- [x] 2. Tích hợp USDA FoodData Central API client (`include_external=true` trên `/foods/search`).
- [x] 3. Seed dữ liệu 16 nhóm món ăn Việt Nam (`pending_review` chờ đối chiếu FCT chính thức).
- [x] 4. Xây dựng tìm kiếm tiếng Việt không dấu (`vietnamese_search.py` & `0003_functions.sql`).
- [x] 5. Quy đổi khẩu phần có nguồn (`serving_units`, `density_g_per_ml`).
- [x] 6. Hoàn thiện đủ 10 hàm `Decimal` Nutrition Calculation Engine + `to_local_date_str`.
