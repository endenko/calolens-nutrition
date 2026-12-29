---
title: Unit Tests
status: active
phase: phase-12
created: 2026-12-27
updated: 2026-12-27
tags:
  - testing
  - unit-tests
dependencies:
  - Test-Plan
related_files:
  - backend/tests/test_health.py
  - backend/tests/test_schemas.py
  - backend/tests/test_auth_and_privacy.py
  - backend/tests/test_nutrition_and_foods.py
  - backend/tests/test_scans_portion_clarify.py
  - backend/tests/test_ocr_and_barcode.py
  - backend/tests/test_meals_stats_personalization.py
  - backend/tests/test_rls_and_security_audit.py
  - backend/tests/test_ai_research.py
verification_status: verified
---

# Unit & Integration Tests (Local Verified)

- **Pytest:** `38 passed, 1 warning` (11 test files trong `backend/tests/`, bao gồm `test_audit_fixes.py` và `test_upgrades.py`).
- **Ruff:** `All checks passed!` trên `backend/app backend/tests ai datasets`.
- **Flutter widget test (`apps/mobile/test/app_smoke_test.dart`):** Chưa chạy do Flutter SDK chưa cài trên máy dev.

Liên kết: [[Test-Plan]] · [[Integration-Tests]] · [[Current-Progress]]
