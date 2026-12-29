---
title: Deployment Guide
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - deployment
  - guide
dependencies:
  - Environment-Setup
  - Deployment-Architecture
related_files:
  - docker-compose.yml
  - backend/Dockerfile
  - .github/workflows/ci.yml
verification_status: reviewed
---

# Deployment Guide

## Chạy backend local (không cần Docker)

```powershell
uv venv backend/.venv --python 3.11
uv pip install --python backend/.venv/Scripts/python.exe -r backend/requirements.txt
backend/.venv/Scripts/uvicorn.exe app.main:app --app-dir backend --reload --port 8000
```

## Chạy bằng Docker Compose (sau khi mở Docker Desktop)

```powershell
Copy-Item .env.example .env
docker compose up --build backend
# Tùy chọn thêm Redis và Postgres local:
# docker compose --profile workers --profile local-db up
```

## Nguyên tắc triển khai Production (Phase 12)

- Không triển khai dịch vụ trả phí khi chưa được người dùng phê duyệt.
- Không commit file `.env` hoặc khóa thật.
- Kiểm tra `/health`, `/ready` và RLS tests trước mọi lần phát hành.

Liên kết: [[Monitoring]] · [[Release-Checklist]] · [[Environment-Setup]]
