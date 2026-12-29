---
title: Database Architecture
status: approved
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - architecture
  - database
  - supabase
dependencies:
  - System-Architecture
related_files:
  - database/README.md
  - docs/CaloLens-Vault/04-Database/ERD.md
  - docs/CaloLens-Vault/04-Database/Tables.md
verification_status: reviewed
---

# Database Architecture (Supabase PostgreSQL + Drift/SQLite)

## Nguyên tắc thiết kế

- **Khóa chính:** UUID (`gen_random_uuid()`) để tương thích offline-first & idempotent sync.
- **Kiểu số học:** `numeric` cho mọi giá trị dinh dưỡng và khối lượng.
- **Thời gian:** `timestamptz` chuẩn UTC; lưu timezone người dùng trong `profiles` để nhóm ngày địa phương chính xác.
- **Tách bạch dự đoán & dữ liệu thật:** `scan_predictions` / `portion_estimates` tách khỏi `meals` / `meal_items`.
- **Snapshot bất biến:** Khi người dùng xác nhận bữa ăn, `meal_items` lưu snapshot dinh dưỡng tại thời điểm ghi nhận để tránh sai lệch lịch sử khi DB thực phẩm cập nhật.
- **Bảo mật:** Row Level Security (RLS) bắt buộc trên mọi bảng cá nhân; dữ liệu catalog công khai chỉ cho phép đọc công khai, ghi qua quyền quản trị.

## Phân nhóm 28 bảng

- **Người dùng & quyền riêng tư (5):** `profiles`, `nutrition_goals`, `dietary_preferences`, `user_consents`, `notifications`
- **Catalog thực phẩm & dinh dưỡng (6):** `food_categories`, `foods`, `food_aliases`, `nutrition_sources`, `food_nutrients`, `serving_units`
- **Công thức & yêu thích (3):** `recipes`, `recipe_ingredients`, `favorite_foods`
- **Nhật ký bữa ăn & chỉ số (4):** `meals`, `meal_items`, `water_logs`, `weight_logs`
- **Quét AI, khẩu phần & hiệu chỉnh (4):** `food_scans`, `scan_predictions`, `portion_estimates`, `user_corrections`
- **Sản phẩm đóng gói & OCR (3):** `packaged_products`, `barcode_records`, `nutrition_label_scans`
- **Hệ thống & chất lượng (3):** `model_versions`, `feedback`, `audit_logs`

Xem sơ đồ đầy đủ tại [[ERD]] · [[Tables]] · [[Relationships]] · [[Security-Policies]] · [[ADR-003-Database]]
