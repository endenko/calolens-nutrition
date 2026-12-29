---
title: Integration Tests
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - testing
  - integration-tests
dependencies:
  - Test-Plan
related_files:
  - docs/CaloLens-Vault/04-Database/Security-Policies.md
verification_status: pending
---

# Integration Tests

Kế hoạch kiểm thử tích hợp theo từng giai đoạn:

- **Phase 03:** Supabase Auth + migrations 28 bảng + RLS dual-user isolation (`user_a` vs `user_b`) + Guest → Registered migration idempotency.
- **Phase 04:** Tra cứu USDA FoodData Central + tìm kiếm tiếng Việt không dấu + API `/nutrition/calculate`.
- **Phase 06:** Upload ảnh → `POST /api/v1/scans` → VLM provider → Pydantic validation → `POST /api/v1/scans/{id}/confirm` idempotent.
- **Phase 09:** Barcode lookup (cache + fallback OCR) & OCR bảng dinh dưỡng (100g vs serving vs package).

Liên kết: [[Test-Plan]] · [[Security-Policies]]
