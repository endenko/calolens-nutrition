---
title: ADR-002 — Hybrid AI Pipeline & Provider Abstraction
status: accepted
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - adr
  - ai
dependencies:
  - AI-Architecture
related_files:
  - backend/app/services/ai_provider.py
  - ai/inference/interfaces.py
verification_status: reviewed
---

# ADR-002: Hybrid AI Pipeline & Provider Abstraction

- **Trạng thái:** Accepted
- **Bối cảnh:** Dự án vừa cần MVP hoạt động sớm để kiểm chứng sản phẩm vừa cần nền tảng nghiên cứu khoa học (YOLO Segmentation, Depth Estimation, Multi-Angle Fusion).
- **Quyết định:**
  - Xây dựng MVP bằng **Vision Language Model API** thông qua interface trừu tượng `FoodRecognitionProvider`.
  - Tách hoàn toàn suy luận nhận diện khỏi động cơ tính toán dinh dưỡng xác định (`nutrition_calculator.py`).
  - Phát triển mô hình CV riêng (E1–E14) song song trong `ai/` và chỉ tích hợp khi đạt kiểm chứng thực tế.
- **Hệ quả:** Đổi provider (Gemini/OpenAI/Qwen-VL) không cần viết lại backend; không bịa số liệu calo từ LLM.

Liên kết: [[AI-Architecture]] · [[Model-Evaluation]]
