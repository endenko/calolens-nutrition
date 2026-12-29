# CaloLens Web Administration Dashboard

Lightweight, zero-build Web Admin UI mounted automatically at `http://127.0.0.1:8000/admin` when the FastAPI backend is running.

## Features

- Live `/health`, `/ready`, and `/api/v1/admin/overview` KPI cards.
- Vietnamese diacritic-insensitive food catalog search & one-click `verified` / `pending_review` toggle (writes `audit_logs`).
- AI model version registry (`GET`/`POST /api/v1/admin/model-versions`).
- Audit logs & user feedback viewer.

## Authentication

- Uses the `X-Admin-Key` header.
- Set `ADMIN_API_KEY` in `.env` for non-development deployments (in `development`/`test` mode, defaults to `dev-admin-key`).
