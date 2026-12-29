---
title: Nutrition Matching
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - ai-research
  - nutrition-matching
dependencies:
  - Vietnamese-Food-Dataset
related_files:
  - backend/app/services/nutrition_calculator.py
  - backend/app/schemas/nutrition.py
verification_status: reviewed
---

# Nutrition Matching

Khớp tên món ăn / nguyên liệu nhận diện từ AI (kèm bí danh vùng miền và tìm kiếm không dấu) vào bản ghi chuẩn trong bảng `foods` và `food_nutrients`.

## Quy tắc khớp bắt buộc

- Ưu tiên nguồn đã xác minh (`verified`) hơn chưa kiểm duyệt (`pending_review`).
- Phân biệt rõ trạng thái sống (`raw`) / chín (`cooked`) và phương pháp chế biến (hấp, nướng, chiên ngập dầu, áp chảo...).
- Tránh đếm trùng: một đĩa cơm tấm chỉ được tính theo `composite_dish` **hoặc** `ingredient_breakdown`, không bao giờ cả hai.
- Nếu không tìm thấy bản ghi khớp tin cậy → gắn cờ cần người dùng xác nhận/chọn thủ công thay vì tự tạo số calo.

Liên kết: [[Backend-Architecture]] · [[Nutrition-API]] · [[Food-Classification]]
