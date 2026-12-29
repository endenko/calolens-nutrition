---
title: Database Migration History
status: active
phase: phase-03
created: 2026-12-27
updated: 2026-12-27
tags:
  - database
  - migrations
dependencies:
  - Tables
related_files:
  - database/migrations/0001_initial_schema.sql
  - database/policies/0002_rls_policies.sql
  - database/functions/0003_functions.sql
  - database/seeds/0004_vietnamese_food_seed.sql
  - database/tests/test_rls_dual_user.sql
verification_status: verified
---

# Migration History

| Version | File | Mô tả | Trạng thái |
| --- | --- | --- | --- |
| `0001` | `database/migrations/0001_initial_schema.sql` | 28 bảng UUID/numeric/timestamptz + indexes | Đã viết & pass static audit (chờ chạy trên Supabase live) |
| `0002` | `database/policies/0002_rls_policies.sql` | RLS cho toàn bộ 28 bảng + private storage buckets | Đã viết & pass static audit 28/28 bảng |
| `0003` | `database/functions/0003_functions.sql` | `search_foods_unaccent`, `daily_nutrition_summary` | Đã viết |
| `0004` | `database/seeds/0004_vietnamese_food_seed.sql` | 16 nhóm món Việt & 3 nguồn dinh dưỡng | Đã viết |
| `test` | `database/tests/test_rls_dual_user.sql` | Kịch bản kiểm thử cách ly `user_a` vs `user_b` | Sẵn sàng chạy trên PostgreSQL/Supabase |

Liên kết: [[Phase-03]] · [[Tables]] · [[Security-Policies]]
