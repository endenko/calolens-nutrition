---
title: ADR-003 — Database & Offline Synchronization
status: accepted
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - adr
  - database
dependencies:
  - Database-Architecture
related_files:
  - database/README.md
  - docs/CaloLens-Vault/04-Database/Tables.md
verification_status: reviewed
---

# ADR-003: Database Design & Offline Synchronization

- **Trạng thái:** Accepted
- **Bối cảnh:** Ứng dụng phải hỗ trợ Guest Mode, xem lại bữa ăn ngoại tuyến, chống trùng khi nâng cấp tài khoản và bảo toàn lịch sử dinh dưỡng khi nguồn dữ liệu cập nhật.
- **Quyết định:**
  - Dùng **Supabase PostgreSQL** (28 bảng, UUID PK, `numeric`, `timestamptz`, RLS) kết hợp **Drift/SQLite** trên mobile.
  - Lưu **nutrition snapshot** trong `meal_items` đã xác nhận.
  - Tách riêng `scan_predictions` khỏi `meals` để không lưu nhầm kết quả chưa xác nhận.
- **Hệ quả:** Lịch sử bữa ăn tái lập được và đồng bộ idempotent an toàn giữa local và cloud.

Liên kết: [[Database-Architecture]] · [[ERD]] · [[Security-Policies]]
