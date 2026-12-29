---
title: Database Tables Catalog (28 tables)
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - database
  - tables
  - schema
dependencies:
  - ERD
related_files:
  - database/README.md
  - docs/CaloLens-Vault/04-Database/Security-Policies.md
verification_status: reviewed
---

# Danh sách 28 bảng (Supabase PostgreSQL)

| STT | Table | Chức năng | RLS |
| --- | --- | --- | --- |
| 01 | `profiles` | Hồ sơ người dùng, múi giờ, ngôn ngữ | Owner-only |
| 02 | `nutrition_goals` | Mục tiêu dinh dưỡng tùy chọn | Owner-only |
| 03 | `dietary_preferences` | Sở thích ăn uống, dị ứng, ăn chay | Owner-only |
| 04 | `food_categories` | Danh mục món ăn (16 nhóm ưu tiên) | Public read |
| 05 | `foods` | Thực phẩm chuẩn (tên Việt/Anh, chế biến, sống/chín) | Public read / Admin write |
| 06 | `food_aliases` | Tên gọi khác và bí danh vùng miền | Public read / Admin write |
| 07 | `nutrition_sources` | Nguồn dữ liệu, phiên bản, giấy phép | Public read / Admin write |
| 08 | `food_nutrients` | Giá trị dinh dưỡng `numeric` trên 100g (null nếu thiếu) | Public read / Admin write |
| 09 | `serving_units` | Đơn vị khẩu phần và hệ số quy đổi gram có nguồn | Public read / Admin write |
| 10 | `recipes` | Công thức món ăn cá nhân | Owner-only |
| 11 | `recipe_ingredients` | Thành phần nguyên liệu công thức | Inherit `recipes` |
| 12 | `meals` | Bữa ăn đã xác nhận (sáng/trưa/tối/phụ) | Owner-only |
| 13 | `meal_items` | Chi tiết bữa ăn kèm nutrition snapshot | Inherit `meals` |
| 14 | `food_scans` | Lịch sử quét ảnh và tham chiếu private storage | Owner-only |
| 15 | `scan_predictions` | Kết quả dự đoán thô của AI | Inherit `food_scans` |
| 16 | `portion_estimates` | Khẩu phần ước lượng, khoảng `[min, max]`, phương pháp | Inherit `scan_predictions` |
| 17 | `user_corrections` | Hiệu chỉnh do người dùng xác nhận (Personal Food Memory) | Owner-only |
| 18 | `packaged_products` | Thông tin thực phẩm đóng gói | Public read / Admin write |
| 19 | `barcode_records` | Dữ liệu mã vạch gắn sản phẩm | Public read / Admin write |
| 20 | `nutrition_label_scans` | Kết quả OCR bảng dinh dưỡng (giữ giá trị gốc & giá trị sửa) | Owner-only |
| 21 | `favorite_foods` | Món ăn yêu thích | Owner-only |
| 22 | `water_logs` | Nhật ký uống nước | Owner-only |
| 23 | `weight_logs` | Nhật ký cân nặng tùy chọn | Owner-only |
| 24 | `notifications` | Thông báo người dùng | Owner-only |
| 25 | `model_versions` | Phiên bản mô hình AI & metadata đánh giá | Public read / Admin write |
| 26 | `feedback` | Góp ý sản phẩm | Owner insert/read |
| 27 | `audit_logs` | Nhật ký kiểm toán hệ thống | Admin only |
| 28 | `user_consents` | Quyền đồng ý dữ liệu (huấn luyện mô hình, phân tích...) | Owner-only |

Liên kết: [[ERD]] · [[Relationships]] · [[Security-Policies]] · [[Migration-History]]
