---
title: Nutrition & Food Catalog API
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - api
  - nutrition
  - barcode
dependencies:
  - Backend-Architecture
related_files:
  - backend/app/api/v1/food.py
  - backend/app/api/v1/nutrition.py
  - backend/app/services/nutrition_calculator.py
verification_status: pending
---

# Nutrition, Food Catalog & Barcode API

| Method | Endpoint | Mô tả | Trạng thái | Phase |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/foods` | Danh sách thực phẩm (phân trang) | Stub `501` | [[Phase-04]] |
| `GET` | `/api/v1/foods/search` | Tìm kiếm tiếng Việt không dấu | Stub `501` | [[Phase-04]] |
| `GET` | `/api/v1/foods/{food_id}` | Chi tiết thực phẩm | Stub `501` | [[Phase-04]] |
| `GET` | `/api/v1/foods/{food_id}/nutrition` | Bản ghi dinh dưỡng theo nguồn | Stub `501` | [[Phase-04]] |
| `GET` | `/api/v1/foods/{food_id}/servings` | Hệ số quy đổi khẩu phần | Stub `501` | [[Phase-04]] |
| `POST` | `/api/v1/foods/custom` | Tạo thực phẩm cá nhân | Stub `501` | [[Phase-04]] |
| `GET` | `/api/v1/barcodes/{barcode}` | Tra cứu sản phẩm qua mã vạch | Stub `501` | [[Phase-09]] |
| `POST` | `/api/v1/nutrition/calculate` | Tính calo & macro bằng `Decimal` | Stub `501` | [[Phase-04]] |
| `POST` | `/api/v1/nutrition/recalculate` | Tính lại sau hiệu chỉnh khẩu phần | Stub `501` | [[Phase-04]] |
| `GET` | `/api/v1/nutrition/daily` | Tổng hợp dinh dưỡng ngày | Stub `501` | [[Phase-04]] |
| `GET` | `/api/v1/nutrition/weekly` | Tổng hợp tuần | Stub `501` | [[Phase-10]] |
| `GET` | `/api/v1/nutrition/monthly` | Tổng hợp tháng | Stub `501` | [[Phase-10]] |

Liên kết: [[Nutrition-Matching]] · [[Tables]] · [[Meal-API]]
