---
title: Test Plan
status: active
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - testing
  - test-plan
dependencies:
  - Acceptance-Criteria
related_files:
  - backend/tests/test_health.py
  - backend/tests/test_schemas.py
  - .github/workflows/ci.yml
verification_status: reviewed
---

# Test Plan

## Các tầng kiểm thử

1. **Unit Tests (Backend & Mobile):** `pytest` kiểm tra schema, `Decimal` calculation engine, middleware, error envelope; `flutter test` kiểm tra widgets & Riverpod providers.
2. **Integration Tests:** API + Supabase PostgreSQL + Storage signed URLs + SQLite sync.
3. **Security / RLS Tests:** Hai tài khoản độc lập (`user_a`, `user_b`) xác minh cách ly hoàn toàn dữ liệu cá nhân.
4. **AI Evaluation:** Đánh giá độc lập recognition, detection, segmentation, portion (g), calories (kcal), latency và chi phí trên tập test cố định.
5. **E2E / Manual QA:** Kiểm tra luồng camera, ánh sáng yếu, offline mode, Guest → Registered migration.

Liên kết: [[Unit-Tests]] · [[Integration-Tests]] · [[AI-Evaluation]] · [[Bug-Tracker]]
