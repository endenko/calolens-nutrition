---
title: Backend Architecture
status: approved
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - architecture
  - backend
  - fastapi
dependencies:
  - System-Architecture
related_files:
  - backend/app/main.py
  - backend/app/core/config.py
  - backend/app/core/errors.py
  - backend/app/services/nutrition_calculator.py
  - backend/app/services/ai_provider.py
verification_status: verified
---

# Backend Architecture (FastAPI)

## Phân tầng mô-đun

| Layer | Đường dẫn | Vai trò |
| --- | --- | --- |
| API Routers | `backend/app/api/v1/` | Endpoints versioned `/api/v1`, validation bằng Pydantic v2 |
| Middleware | `backend/app/middleware/request_id.py` | Gắn `X-Request-ID` cho truy vết toàn trình |
| Core | `backend/app/core/` | `config.py`, `logging.py` (JSON + redaction), `errors.py` (envelope chuẩn) |
| Schemas | `backend/app/schemas/` | Hợp đồng dữ liệu (`common`, `nutrition`, `analysis`) |
| Services | `backend/app/services/` | `ai_provider.py` (interface trừu tượng), `nutrition_calculator.py` (`Decimal`) |
| Models / Repos | `backend/app/models/`, `repositories/` | Ánh xạ & truy cập dữ liệu Supabase PostgreSQL (Phase 03) |
| Workers | `backend/app/workers/` | Tác vụ nền Redis + Worker khi cần |

## Động cơ tính dinh dưỡng xác định (`nutrition_calculator.py`)

- Sử dụng `decimal.Decimal` xuyên suốt, làm tròn chỉ ở ranh giới output (`0.1 kcal`, `0.01 g`).
- Mọi giá trị thiếu (`None`) được giữ nguyên là `None`, không bao giờ ép thành `0`.
- Quy đổi `ml → g` bắt buộc có `density_g_per_ml`; đơn vị gia dụng (`bowl`, `plate`, `spoon`...) bắt buộc có `ServingConversion` có nguồn rõ ràng.
- Hàm `calculate_estimation_range` tính khoảng `[min_kcal, max_kcal]` dựa trên cận khối lượng `[lower_weight_g, upper_weight_g]` (ghi rõ không phải khoảng tin cậy thống kê).

## Quản lý lỗi & khả năng quan sát

- Toàn bộ lỗi domain kế thừa `AppError` và trả JSON nhất quán `{ "error": { "code", "message", "request_id", "details" } }`.
- Endpoint chưa triển khai trả `HTTP 501` nêu rõ `target_phase`, không trả dữ liệu giả.
- Structured JSON logger tự động che `authorization`, `api_key`, `token`, `image_bytes`, `password`...

Liên kết: [[Food-Analysis-API]] · [[Nutrition-API]] · [[Meal-API]] · [[ADR-001-Technology-Stack]]
