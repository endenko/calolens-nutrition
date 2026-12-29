---
title: Portion Estimation
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - ai-research
  - portion-estimation
dependencies:
  - Food-Segmentation
  - Depth-Estimation
related_files:
  - ai/inference/interfaces.py
  - backend/app/schemas/analysis.py
verification_status: reviewed
---

# Portion Estimation

Hệ thống ước lượng khối lượng ăn được (edible weight) theo 6 chiến lược mô-đun hóa (triển khai ở [[Phase-08]]).

| Method | Tên | Điều kiện áp dụng |
| --- | --- | --- |
| 1 | Food-Specific Serving Prior | Mặc định khi chỉ có ảnh đơn (nhỏ/vừa/lớn) |
| 2 | Reference Object Calibration | Khi người dùng nhập đường kính đĩa/chén hoặc vật chuẩn |
| 3 | Segmentation-Based Area | Chỉ khi có tỉ lệ chuẩn & giả định món ăn rõ ràng |
| 4 | Monocular Depth Estimation | Hỗ trợ hình học tương đối & thể tích khi có hiệu chuẩn |
| 5 | Multi-Angle Estimation | Ảnh top-down + 45° + ngang (E14) |
| 6 | User-Assisted Estimation | Khối lượng cân thực tế, phần ăn, % tiêu thụ (ưu tiên cao nhất) |

## Nguyên tắc trung thực

Không quy đổi diện tích pixel trực tiếp sang gram nếu không có tỉ lệ chuẩn. Không gọi khoảng `[lower_weight_g, upper_weight_g]` là khoảng tin cậy thống kê khi chưa kiểm chứng trên tập dữ liệu thực nghiệm.

Liên kết: [[Depth-Estimation]] · [[Nutrition-Matching]] · [[AI-Architecture]]
