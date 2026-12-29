---
title: Vietnamese Food Dataset
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - ai-research
  - dataset
  - vietnamese-food
dependencies:
  - Product-Requirements
related_files:
  - datasets/README.md
verification_status: reviewed
---

# Vietnamese Food Dataset

## 16 nhóm món ăn ưu tiên

Cơm · Bún · Mì · Phở · Bánh mì · Đặc sản miền Trung · Món ăn vặt · Đồ uống · Hải sản · Thịt · Rau củ · Trái cây · Gia vị · Món chay · Thức ăn nhanh · Đồ đóng gói.

## Nguồn dữ liệu dinh dưỡng tham chiếu

1. Bảng thành phần thực phẩm Việt Nam được xác minh và có quyền sử dụng hợp lệ.
2. USDA FoodData Central API (dữ liệu nền).
3. Open Food Facts (sản phẩm đóng gói, kiểm tra license và chất lượng).
4. Nhãn dinh dưỡng nhà sản xuất xác minh.
5. Công thức có cân đo định lượng rõ ràng.
6. Thực phẩm & công thức do người dùng tự tạo.

## Quy tắc chống rò rỉ dữ liệu & quyền riêng tư

- Không scrape cơ sở dữ liệu hạn chế bản quyền.
- Không commit ảnh thô hoặc dữ liệu cá nhân lên Git (`datasets/raw/`, `datasets/private/`).
- Tất cả ảnh chụp nhiều góc của cùng một bữa ăn vật lý phải nằm trong cùng một tập (`train` / `val` / `test`).

Liên kết: [[Food-Detection]] · [[Nutrition-Matching]] · [[Model-Evaluation]]
