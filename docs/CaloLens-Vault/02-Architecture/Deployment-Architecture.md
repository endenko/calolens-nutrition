---
title: Deployment Architecture
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - architecture
  - deployment
  - cost-control
dependencies:
  - System-Architecture
related_files:
  - docker-compose.yml
  - backend/Dockerfile
  - .github/workflows/ci.yml
verification_status: reviewed
---

# Deployment Architecture

## Môi trường

- **Local Development:** FastAPI chạy qua `backend/.venv` hoặc `docker compose up backend`; tùy chọn profile `workers` (Redis) và `local-db` (PostgreSQL 16).
- **CI (GitHub Actions):** `.github/workflows/ci.yml` tự động chạy `ruff check` + `pytest` cho `backend/` và `flutter analyze` + `flutter test` cho `apps/mobile/`.
- **Staging / Production (Phase 12):** Container hóa FastAPI Backend, kết nối Supabase PostgreSQL/Auth/Storage; không tự động triển khai dịch vụ trả phí nếu chưa được phê duyệt.

## Kiểm soát chi phí AI & hạ tầng

1. **Client-side filtering:** Kiểm tra độ mờ/ánh sáng và nén ảnh trước khi upload.
2. **Quota & Rate Limit:** `RATE_LIMIT_PER_MINUTE` và `MAX_UPLOAD_MB` trong `Settings`.
3. **Cache:** Cache kết quả barcode & tìm kiếm USDA/Open Food Facts trên PostgreSQL/SQLite.
4. **Model routing:** Ưu tiên VLM chi phí thấp cho chế độ quét nhanh; ghi nhận `cost_per_scan_usd` trong bảng đánh giá.
5. **Async workers:** Chỉ bật Redis + Worker khi thời gian suy luận hoặc lưu lượng vượt ngưỡng đồng bộ.

Liên kết: [[Environment-Setup]] · [[Deployment-Guide]] · [[Monitoring]] · [[Release-Checklist]]
