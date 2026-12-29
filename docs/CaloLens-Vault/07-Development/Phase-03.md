---
title: Phase 03 — Database & Authentication
status: implemented-local-verified
phase: phase-03
created: 2026-12-27
updated: 2026-12-27
tags:
  - development
  - phase-03
dependencies:
  - Phase-01
  - Phase-02
related_files:
  - database/migrations/0001_initial_schema.sql
  - database/policies/0002_rls_policies.sql
  - backend/app/core/auth.py
  - backend/app/api/v1/auth.py
  - backend/app/repositories/sqlite_store.py
verification_status: verified
---

# Phase 03 — Database & Authentication

> **Trạng thái:** `implemented-local-verified` (SQL 28 bảng & RLS pass static audit; Auth/isolation/migration pass pytest trên SQLite; chờ chạy live trên Supabase PostgreSQL).

## 6 bước triển khai

- [~] 1. Khởi tạo Supabase project & cấu hình môi trường (chờ Supabase CLI / cloud project).
- [x] 2. Viết SQL migrations cho 28 bảng (`0001_initial_schema.sql`).
- [x] 3. Viết RLS policies (`0002_rls_policies.sql`) + kiểm tra tĩnh 28/28 bảng + kịch bản `test_rls_dual_user.sql`.
- [x] 4. Tích hợp xác thực backend (`auth.py`: Supabase Bearer token + dev/test `X-Test-User-Id`).
- [x] 5. Tạo hồ sơ người dùng (`GET/PATCH /api/v1/auth/me`, goals, preferences, consents, export, delete).
- [x] 6. Xây dựng Guest Mode + Drift/SQLite schema + luồng migration chống trùng (`POST /api/v1/auth/migrate-guest`).
