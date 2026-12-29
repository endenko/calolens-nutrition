# API Contracts & Testing (Updated 2026-12-27)
- Live FastAPI routes (SQLite-backed offline store, user-isolated):
  - System: GET /health, GET /ready, GET /api/v1/openapi.json
  - Auth/Privacy: GET/PATCH /api/v1/auth/me, POST /api/v1/auth/migrate-guest, GET /api/v1/account/export, DELETE /api/v1/account
  - Foods/Barcode: GET /api/v1/foods, /foods/search, /foods/{id}, /nutrition, /servings, POST /foods/custom, GET /api/v1/barcodes/{barcode}
  - Nutrition: POST /api/v1/nutrition/calculate, /recalculate, GET /daily, /weekly, /monthly
  - Scans/OCR/Before-After: POST /api/v1/scans, GET/DELETE /scans/{id}, POST /clarify, /confirm (idempotent), /retry, /scans/before-after, /ocr/nutrition-label
  - Meals/Recipes/Stats: CRUD /api/v1/meals, CRUD /api/v1/recipes, GET /statistics/summary, GET/POST /water-logs, /weight-logs, /favorites
  - Personalization/Assistant: POST /api/v1/corrections, GET /memory/suggestions (consent-gated), POST /feedback, POST /assistant/query
- Test command (Windows PowerShell 5.1):
  `$env:PYTHONPATH="."; backend/.venv/Scripts/pytest.exe backend/tests -v; backend/.venv/Scripts/ruff.exe check backend/app backend/tests ai`
