---
title: Food Detection
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - ai-research
  - detection
dependencies:
  - AI-Architecture
related_files:
  - ai/inference/interfaces.py
  - ai/configs/experiments.yaml
verification_status: reviewed
---

# Food Detection

Module phát hiện nhiều món ăn trong cùng một bức ảnh (bắt đầu triển khai ở [[Phase-07]]).

## Ứng viên mô hình thử nghiệm

- `YOLOv8s-seg` (E1 — baseline)
- `YOLO11s-seg` (E2)
- `YOLO26s-seg` (E3)
- `YOLOE Zero-shot` (E4) & `YOLOE Fine-tuned` (E5)

Coi tất cả là ứng viên nghiên cứu: phải kiểm tra giấy phép (AGPL/commercial), runtime ONNX/PyTorch và hiệu năng thực tế trước khi chọn cho sản phẩm. Không giả định mô hình pretrained chung đã nhận diện tốt món Việt.

## Tình huống thách thức cần xử lý

Nhiều món trên đĩa/bàn, chồng lấp, món trộn, thức ăn trong tô, đồ uống trong suốt, topping nhỏ, nước chấm/sốt, món khuất một phần và món ăn chung.

## Chỉ số đánh giá

`mAP@50`, `mAP@50:95`, Precision, Recall (xem [[Model-Evaluation]]).

Liên kết: [[Food-Segmentation]] · [[Food-Classification]] · [[Vietnamese-Food-Dataset]]
