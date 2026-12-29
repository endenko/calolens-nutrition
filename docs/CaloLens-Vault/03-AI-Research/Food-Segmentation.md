---
title: Food Segmentation
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - ai-research
  - segmentation
dependencies:
  - Food-Detection
related_files:
  - ai/inference/interfaces.py
verification_status: reviewed
---

# Food Segmentation

Phân vùng từng món ăn (instance segmentation) phục vụ highlight tương tác trên ảnh và tính diện tích hiển thị.

## Hướng tiếp cận

- So sánh `YOLOv8s-seg`, `YOLO11s-seg`, `YOLO26s-seg`, `YOLOE` (E1–E5).
- Tinh chỉnh mask bằng `YOLO + SAM` (E6).
- Mỗi `DetectedFoodInstance` lưu `instance_id`, `bounding_box`, `segmentation_mask_ref`, `predicted_class`, `alternative_classes`, `detection_confidence`, `model_version`.

## Chỉ số đánh giá

Mask IoU, Dice coefficient, Mask `mAP@50`, Mask `mAP@50:95`.

Liên kết: [[Portion-Estimation]] · [[Depth-Estimation]] · [[Model-Evaluation]]
