---
title: Food Analysis API
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - api
  - food-analysis
  - ocr
dependencies:
  - Backend-Architecture
  - AI-Architecture
related_files:
  - backend/app/api/v1/analysis.py
  - backend/app/schemas/analysis.py
verification_status: pending
---

# Food Analysis & OCR API

| Method | Endpoint | Mô tả | Trạng thái | Phase |
| --- | --- | --- | --- | --- |
| `POST` | `/api/v1/scans` | Gửi ảnh bữa ăn phân tích AI | Stub `501` | [[Phase-06]] |
| `GET` | `/api/v1/scans/{scan_id}` | Lấy trạng thái & kết quả quét | Stub `501` | [[Phase-06]] |
| `POST` | `/api/v1/scans/{scan_id}/clarify` | Trả lời câu hỏi làm rõ & tính lại | Stub `501` | [[Phase-08]] |
| `POST` | `/api/v1/scans/{scan_id}/confirm` | Xác nhận & lưu nhật ký (idempotent) | Stub `501` | [[Phase-06]] |
| `POST` | `/api/v1/scans/{scan_id}/retry` | Thử lại phân tích lỗi | Stub `501` | [[Phase-06]] |
| `DELETE` | `/api/v1/scans/{scan_id}` | Xóa bản ghi quét và ảnh riêng tư | Stub `501` | [[Phase-06]] |
| `POST` | `/api/v1/ocr/nutrition-label` | OCR bảng dinh dưỡng | Stub `501` | [[Phase-09]] |

Hợp đồng JSON đầu ra: `FoodAnalysisResponse` trong `backend/app/schemas/analysis.py` (đã có unit tests kiểm tra `weight_range_g` và `estimated_range_kcal`).

Liên kết: [[AI-Architecture]] · [[Portion-Estimation]] · [[Nutrition-API]]
