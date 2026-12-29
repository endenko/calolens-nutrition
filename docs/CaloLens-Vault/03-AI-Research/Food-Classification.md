---
title: Food Classification
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - ai-research
  - classification
dependencies:
  - Food-Detection
related_files:
  - ai/configs/experiments.yaml
verification_status: reviewed
---

# Food Classification

Phân loại món ăn Việt Nam & nguyên liệu vùng cắt (cropped/masked regions).

## Hướng thử nghiệm

- **E0:** Vision Language Model trực tiếp (baseline MVP).
- **E7:** YOLO + RGB Classifier trên vùng cắt bbox.
- **E8:** YOLO + Masked RGB để giảm nhiễu nền (bát đĩa, mặt bàn).
- **E9:** RGB + Mask Fusion kết hợp hình dạng và màu sắc.
- **E11:** YOLO + VLM để nhận diện ngữ nghĩa sâu hơn cho món hỗn hợp (phở, bún, cơm tấm).

## Chỉ số đánh giá

Top-1 Accuracy, Top-5 Accuracy, Precision, Recall, Macro F1-score, Confusion Matrix.

Liên kết: [[Food-Detection]] · [[Nutrition-Matching]] · [[Model-Evaluation]]
