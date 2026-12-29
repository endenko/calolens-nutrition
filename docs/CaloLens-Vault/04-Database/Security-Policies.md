---
title: Database Security Policies (RLS & Storage)
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - database
  - security
  - rls
  - privacy
dependencies:
  - Tables
related_files:
  - docs/CaloLens-Vault/09-Decisions/ADR-004-Privacy.md
verification_status: reviewed
---

# Security Policies (Row Level Security & Storage)

## Nguyên tắc bảo mật

- Bật `ALTER TABLE ... ENABLE ROW LEVEL SECURITY` trên toàn bộ bảng dữ liệu người dùng.
- Người dùng chỉ được phép đọc/tạo/sửa/xóa bản ghi có `user_id = auth.uid()`.
- Bảng con (`meal_items`, `scan_predictions`, `portion_estimates`, `recipe_ingredients`) kiểm tra quyền sở hữu qua `EXISTS` join lên bảng cha.
- Catalog công khai (`foods`, `food_nutrients`, `serving_units`, `nutrition_sources`, `barcode_records`) cho phép `SELECT` công khai; mọi thay đổi ghi chỉ qua `service_role` từ quy trình quản trị backend.
- **Không bao giờ** nhúng `SUPABASE_SERVICE_ROLE_KEY` vào Flutter app.

## Private Storage Buckets

- Bucket `meal-photos` và `nutrition-labels` để chế độ **private**.
- Đường dẫn object: `{user_id}/{scan_id}/{filename}`.
- Truy cập ảnh qua **temporary signed URLs** (hết hạn ngắn, ví dụ 5–15 phút).

## Kế hoạch kiểm thử RLS (Phase 03)

Sử dụng hai tài khoản kiểm thử độc lập (`user_a`, `user_b`) để xác minh:
1. `user_a` không thể `SELECT`, `UPDATE`, `DELETE` bản ghi `meals`, `food_scans`, `user_corrections`, `water_logs`, `weight_logs` của `user_b`.
2. `user_a` không thể tạo signed URL tới đường dẫn ảnh `user_b/...`.
3. `anon` / authenticated user không thể `INSERT/UPDATE/DELETE` vào `foods` hoặc `food_nutrients` toàn cục.

Liên kết: [[ADR-004-Privacy]] · [[Integration-Tests]] · [[Phase-03]]
