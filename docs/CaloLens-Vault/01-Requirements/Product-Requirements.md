---
title: Product Requirements Document (PRD)
status: approved
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - requirements
  - prd
dependencies:
  - Project-Overview
related_files:
  - docs/CaloLens-Vault/01-Requirements/Functional-Requirements.md
  - docs/CaloLens-Vault/01-Requirements/Non-Functional-Requirements.md
verification_status: reviewed
---

# Product Requirements

## Tầm nhìn & Thị trường mục tiêu

- **Tên ứng dụng:** CaloLens
- **Khẩu hiệu:** "Chụp món ăn, hiểu dinh dưỡng."
- **Ngôn ngữ chính:** Tiếng Việt (ưu tiên dấu tiếng Việt và tìm kiếm không dấu). Ngôn ngữ phụ: Tiếng Anh.
- **Nền tảng:** Android và iOS (Flutter). Tùy chọn Web Admin Dashboard (`apps/admin/`).
- **Định hướng:** Mobile-first, Offline-capable, Modular Hybrid AI.

## 15 mục tiêu sản phẩm cốt lõi

1. Nhận diện món ăn từ ảnh chụp.
2. Phát hiện nhiều món trong cùng một bức ảnh.
3. Phân vùng (segment) từng vùng món ăn.
4. Ước lượng khẩu phần và khối lượng ăn được.
5. Ước lượng calories và macronutrients (protein, carb, fat, fiber).
6. Ưu tiên nhận diện ẩm thực Việt Nam.
7. Quét bảng thành phần dinh dưỡng bằng OCR.
8. Quét mã vạch sản phẩm đóng gói.
9. Theo dõi bữa ăn và dinh dưỡng hằng ngày.
10. Phân tích lịch sử dinh dưỡng theo tuần và tháng.
11. Hỗ trợ theo dõi dinh dưỡng cá nhân hóa (tùy chọn).
12. Học từ hiệu chỉnh đã xác nhận của người dùng (Personal Food Memory).
13. Hiển thị minh bạch khoảng ước tính và mức độ không chắc chắn.
14. Hỗ trợ truy cập ngoại tuyến các bản ghi đã lưu.
15. Duy trì kho tri thức dự án có cấu trúc (Obsidian + Graphify + Serena).

## Nguyên tắc trung thực sản phẩm

- Không bao giờ bịa kết quả nhận diện AI hoặc sinh ngẫu nhiên calories.
- Không gọi khối lượng ước tính là khối lượng đo thực tế.
- Không tự động lưu dự đoán AI chưa được người dùng xác nhận vào nhật ký.
- Không đưa ra lời khuyên y tế, chẩn đoán hoặc khuyến nghị nhịn ăn cực đoan.

Xem thêm: [[User-Stories]] · [[Functional-Requirements]] · [[Non-Functional-Requirements]] · [[Acceptance-Criteria]]
