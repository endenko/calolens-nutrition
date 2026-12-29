---
title: Depth Estimation
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - ai-research
  - depth
dependencies:
  - Food-Segmentation
related_files:
  - ai/inference/interfaces.py
verification_status: reviewed
---

# Depth Estimation

Sử dụng bản đồ độ sâu (monocular depth) để hỗ trợ suy luận hình học tương đối và thể tích thực phẩm (E10, E12, E14).

## Ràng buộc khoa học

- Độ sâu đơn mắt (relative monocular depth) **không** phải độ sâu mét tuyệt đối (`is_metric = False`) nếu thiếu thông tin hiệu chuẩn camera hoặc vật chuẩn kích thước biết trước.
- Mỗi `DepthSummary` phải lưu rõ `is_metric`, `model_version` và `calibration_method`.
- Đánh giá trên tập cân thực tế để đo MAE (g) và RMSE (g) trước khi bật trong luồng người dùng.

Liên kết: [[Portion-Estimation]] · [[Model-Evaluation]] · [[Experiment-Results]]
