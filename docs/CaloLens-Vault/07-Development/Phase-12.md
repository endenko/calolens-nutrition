---
title: Phase 12 — Testing, Optimization & Deployment
status: implemented-local-verified
phase: phase-12
created: 2026-12-27
updated: 2026-12-27
tags:
  - development
  - phase-12
dependencies:
  - Phase-08
  - Phase-09
  - Phase-10
  - Phase-11
related_files:
  - .github/workflows/ci.yml
  - backend/app/middleware/rate_limit.py
  - backend/tests/test_rls_and_security_audit.py
  - docs/CaloLens-Vault/11-Deployment/Release-Checklist.md
verification_status: verified
---

# Phase 12 — Testing, Optimization & Deployment

> **Trạng thái:** `implemented-local-verified` (toàn bộ pytest, ruff, static RLS/security/Dart audit, Graphify & Vault check PASS; chưa build APK/AAB hoặc deploy production).

## 6 bước triển khai

- [x] 1. Suite unit + integration tests backend/AI (`backend/tests/`).
- [~] 2. Kiểm thử AI với dữ liệu ảnh món Việt thực tế (chờ dataset & API key).
- [x] 3. Static RLS (28/28 bảng), secret scan Flutter, import/callback/brace audit Flutter, export & delete account, `RateLimitMiddleware`.
- [~] 4. Tối ưu tốc độ/bộ nhớ/chi phí khi chạy mô hình thật (đã có rate limit & upload validation).
- [~] 5. Build Android APK/AAB / iOS (chờ cài Flutter SDK & macOS/Xcode cho iOS).
- [~] 6. Hoàn thiện tài liệu & release checklist (chưa deploy production trả phí).
