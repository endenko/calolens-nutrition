---
title: Statistics & System API
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - api
  - statistics
  - system
dependencies:
  - Backend-Architecture
related_files:
  - backend/app/api/v1/statistics.py
  - backend/app/main.py
verification_status: verified
---

# Statistics & System Health API

| Method | Endpoint | Mô tả | Trạng thái | Phase |
| --- | --- | --- | --- | --- |
| `GET` | `/health` | Liveness probe + `X-Request-ID` | **Đã chạy & test** | [[Phase-01]] |
| `GET` | `/ready` | Readiness probe phản ánh cấu hình thật | **Đã chạy & test** | [[Phase-01]] |
| `GET` | `/api/v1/statistics/summary` | Thống kê dinh dưỡng theo khoảng ngày | Stub `501` | [[Phase-10]] |

> Quy tắc thống kê: phân biệt rõ ngày chưa ghi chép bữa ăn với ngày xác nhận `0 kcal`; không lấy trung bình sai lệch bằng cách coi ngày trống là 0.

Liên kết: [[Nutrition-API]] · [[Meal-API]] · [[Unit-Tests]]
