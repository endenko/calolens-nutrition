---
title: Functional Requirements
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - requirements
  - functional
dependencies:
  - Product-Requirements
related_files:
  - docs/CaloLens-Vault/05-API/Food-Analysis-API.md
  - docs/CaloLens-Vault/06-UI-UX/Screen-Inventory.md
verification_status: reviewed
---

# Functional Requirements

## 1. Xác thực & Hồ sơ (FR-AUTH)
- Hỗ trợ email/mật khẩu, Google Sign-In, Apple Sign-In (khi cấu hình), quên mật khẩu, xác minh email, Guest Mode, đăng xuất, xóa tài khoản và xuất dữ liệu.
- Chuyển đổi dữ liệu Guest → Registered an toàn, chống trùng lặp bản ghi.

## 2. Camera & Kiểm tra ảnh (FR-CAM)
- 10 chế độ quét: AI Food Scan, Multi-Food Scan, Vietnamese Food Scan, Barcode Scanner, Nutrition Label OCR, Before & After, Manual Input, Recipe Scanner, Drink Scanner, Multi-Angle Scan.
- Kiểm tra chất lượng trước suy luận: mờ, thiếu sáng, cháy sáng, che khuất, món ngoài khung, độ phân giải, định dạng (`JPEG`, `PNG`, `WebP`, `HEIC`).

## 3. Nhận diện, Khẩu phần & Làm rõ AI (FR-AI)
- Pipeline Hybrid AI: chất lượng ảnh → tiền xử lý → YOLO Segmentation / VLM / Depth Estimation → hợp nhất → ước lượng khẩu phần → câu hỏi làm rõ → tra cứu dinh dưỡng → tính toán `Decimal` → xác nhận người dùng.
- Tuyệt đối không tính trùng cả món hoàn chỉnh và nguyên liệu thành phần.
- Lưu `model_version`, `estimation_method`, `portion_uncertainty` và `nutrition_source` cho mọi mục.

## 4. Dinh dưỡng, OCR, Barcode & Công thức (FR-NUT)
- Tìm kiếm món ăn tiếng Việt không dấu.
- Quy đổi đơn vị (`g`, `kg`, `ml`, `bowl`, `plate`, `cup`, `spoon`, `piece`, `slice`, `package`) chỉ qua hệ số có nguồn hoặc mật độ (`density_g_per_ml`).
- OCR bảng dinh dưỡng phân biệt rõ per 100g / 100ml / serving / package.
- Barcode lookup: cache local → database ngoài → fallback OCR hoặc nhập thủ công.

## 5. Nhật ký, Thống kê & Cá nhân hóa (FR-LOG)
- 4 nhóm bữa: Sáng, Trưa, Tối, Phụ; theo dõi nước uống và cân nặng tùy chọn.
- Thống kê Hôm nay, Hôm qua, 7 ngày, 30 ngày, Tháng này, Tháng trước, tùy chỉnh.
- Personal Food Memory tách biệt khỏi huấn luyện mô hình chung.

Liên kết: [[Non-Functional-Requirements]] · [[AI-Architecture]] · [[Tables]]
