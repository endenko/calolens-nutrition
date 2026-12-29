---
title: Phase 07 — Computer Vision Enhancement
status: scaffolded-no-gpu-training
phase: phase-07
created: 2026-12-27
updated: 2026-12-27
tags:
  - development
  - phase-07
dependencies:
  - Phase-06
related_files:
  - ai/detection/yolo_detector.py
  - ai/segmentation/mask_refiner.py
  - ai/multimodal/hybrid_fusion.py
  - ai/evaluation/metrics.py
  - ai/evaluation/splitter.py
  - ai/training/run_experiment.py
verification_status: verified
---

# Phase 07 — Computer Vision Enhancement

> **Trạng thái:** `scaffolded-no-gpu-training` (pipeline & metrics & anti-leakage splitter pass pytest và dry-run; chưa huấn luyện GPU theo quy tắc dự án).

## 6 bước triển khai

- [x] 1. Anti-leakage meal-level splitter (`splitter.py`, seeds `0/1/2`).
- [x] 2. Adapter YOLO Segmentation (`yolo_detector.py`, lazy import).
- [x] 3. Bộ metrics đánh giá mask IoU/Dice/mAP (`metrics.py`) + SAM refiner (`mask_refiner.py`).
- [x] 4. Widget `FoodDetectionOverlay` trên mobile.
- [x] 5. Hybrid fusion YOLO + Depth + VLM (`hybrid_fusion.py`, chống đếm trùng).
- [~] 6. Huấn luyện & chọn mô hình E1–E11 (chờ dataset món Việt & phê duyệt GPU).
