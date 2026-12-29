---
title: Monitoring & Observability
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - deployment
  - monitoring
dependencies:
  - Deployment-Architecture
related_files:
  - backend/app/core/logging.py
  - backend/app/middleware/request_id.py
verification_status: reviewed
---

# Monitoring & Observability

- **Request tracing:** Header `X-Request-ID` tự động gắn vào mọi phản hồi HTTP và log.
- **Structured logs:** JSON một dòng, tự động ẩn (`[REDACTED]`) các trường nhạy cảm (`authorization`, `api_key`, `password`, `token`, `image_bytes`...).
- **Health probes:** `/health` (liveness) và `/ready` (readiness phản ánh trung thực trạng thái cấu hình Supabase & AI provider).
- **Chi phí & AI latency (Phase 06+):** Theo dõi `e2e_latency_ms`, error rate, timeout rate và `cost_per_scan_usd` theo `model_version` mà không lưu nội dung ảnh cá nhân vào log.

Liên kết: [[Deployment-Guide]] · [[Release-Checklist]]
