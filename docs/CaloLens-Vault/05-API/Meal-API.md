---
title: Meal & Recipe API
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - api
  - meals
  - recipes
dependencies:
  - Backend-Architecture
related_files:
  - backend/app/api/v1/meals.py
  - backend/app/api/v1/recipes.py
  - backend/app/api/v1/feedback.py
verification_status: pending
---

# Meal, Recipe & Feedback API

| Method | Endpoint | Mô tả | Trạng thái | Phase |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/meals` | Danh sách bữa ăn đã xác nhận | Stub `501` | [[Phase-10]] |
| `POST` | `/api/v1/meals` | Tạo bữa ăn đã xác nhận | Stub `501` | [[Phase-10]] |
| `GET` | `/api/v1/meals/{meal_id}` | Chi tiết bữa ăn | Stub `501` | [[Phase-10]] |
| `PATCH` | `/api/v1/meals/{meal_id}` | Cập nhật bữa ăn | Stub `501` | [[Phase-10]] |
| `DELETE` | `/api/v1/meals/{meal_id}` | Xóa bữa ăn | Stub `501` | [[Phase-10]] |
| `GET` | `/api/v1/recipes` | Danh sách công thức cá nhân | Stub `501` | [[Phase-10]] |
| `POST` | `/api/v1/recipes` | Tạo công thức và tính dinh dưỡng | Stub `501` | [[Phase-10]] |
| `PATCH` | `/api/v1/recipes/{recipe_id}` | Cập nhật công thức | Stub `501` | [[Phase-10]] |
| `DELETE` | `/api/v1/recipes/{recipe_id}` | Xóa công thức | Stub `501` | [[Phase-10]] |
| `POST` | `/api/v1/corrections` | Ghi nhận hiệu chỉnh người dùng | Stub `501` | [[Phase-11]] |
| `POST` | `/api/v1/feedback` | Gửi góp ý sản phẩm | Stub `501` | [[Phase-11]] |

Liên kết: [[Food-Analysis-API]] · [[Statistics-API]] · [[Tables]]
