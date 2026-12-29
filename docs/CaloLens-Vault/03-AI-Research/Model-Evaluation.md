---
title: Model Evaluation Protocol
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - ai-research
  - evaluation
dependencies:
  - Vietnamese-Food-Dataset
related_files:
  - ai/configs/experiments.yaml
  - ai/README.md
verification_status: reviewed
---

# Model Evaluation Protocol

Đề tài nghiên cứu: *"A Multimodal Framework for Vietnamese Food Recognition and Calorie Estimation Using RGB Images, Instance Segmentation and Depth Information"*.

## Nhóm chỉ số đánh giá tách biệt

- **Recognition:** Top-1 Acc, Top-5 Acc, Precision, Recall, Macro F1, Confusion Matrix.
- **Detection:** `mAP@50`, `mAP@50:95`, Precision, Recall.
- **Segmentation:** Mask IoU, Dice, Mask `mAP@50`, Mask `mAP@50:95`.
- **Portion (g):** MAE, RMSE, Median AE, Relative Error.
- **Calories (kcal):** MAE, Median AE, Relative Error, % trong ±10%, % trong ±20%, range coverage, avg range width.
- **System:** model size, params, FLOPs, CPU/GPU/E2E latency, peak memory, cost per scan.

## Giao thức tái lập

- Ground truth khối lượng cân bằng cân bếp thực tế.
- Seeds `0`, `1`, `2` cho mô hình có huấn luyện; báo cáo `mean ± std`.
- Tắt dropout khi val/test; không dùng TTA trừ khi khai báo là điều kiện thí nghiệm riêng.
- Giữ chung tập test cho mọi cấu hình E0–E14.

Liên kết: [[Experiment-Results]] · [[AI-Evaluation]] · [[Phase-07]] · [[Phase-08]]
