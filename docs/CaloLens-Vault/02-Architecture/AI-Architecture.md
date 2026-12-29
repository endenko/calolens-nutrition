---
title: AI Architecture
status: approved
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - architecture
  - ai
  - computer-vision
dependencies:
  - System-Architecture
related_files:
  - backend/app/services/ai_provider.py
  - ai/inference/interfaces.py
  - ai/configs/experiments.yaml
verification_status: reviewed
---

# AI Architecture (Hybrid Computer Vision + Multimodal AI)

## Pipeline suy luận tổng thể

```mermaid
flowchart TD
    Img["Ảnh món ăn"] --> QC["Kiểm tra chất lượng ảnh"]
    QC --> Pre["Tiền xử lý ảnh"]
    Pre --> YOLO["YOLO Segmentation"]
    Pre --> VLM["Vision Language Model"]
    Pre --> Depth["Depth Estimation"]
    YOLO --> Seg["Phân vùng món ăn"]
    VLM --> Rec["Nhận diện món & nguyên liệu"]
    Depth --> Vol["Ước lượng thể tích"]
    Seg --> Fuse["Hợp nhất kết quả"]
    Rec --> Fuse
    Vol --> Fuse
    Fuse --> Portion["Ước lượng khẩu phần"]
    Portion --> Check{"Đủ thông tin?"}
    Check -->|Chưa| Ask["Câu hỏi làm rõ (Clarification)"]
    Ask --> Portion
    Check -->|Có| Lookup["Tra cứu dữ liệu dinh dưỡng"]
    Lookup --> Calc["Tính Calories & Macros (Decimal)"]
    Calc --> Confirm["Người dùng xác nhận"]
    Confirm --> Save["Lưu nhật ký"]
```

## Interface thay thế Provider (`FoodRecognitionProvider`)

Backend giao tiếp với AI qua lớp trừu tượng `FoodRecognitionProvider` (`backend/app/services/ai_provider.py`) để có thể hoán đổi Gemini, OpenAI, Qwen-VL hoặc mô hình tự host mà không viết lại API.

Các tách biệt bắt buộc trong đầu ra VLM:
- Thông tin nhìn thấy trực tiếp vs nguyên liệu có khả năng ẩn vs thành phần chưa rõ.
- Thông tin người dùng xác nhận vs giá trị dinh dưỡng lấy từ cơ sở dữ liệu.
- Mọi JSON trả về phải qua kiểm tra Pydantic (`FoodAnalysisResponse`).
- Confidence tự báo cáo của LLM không được coi là xác suất đã hiệu chuẩn (calibrated probability) nếu chưa kiểm nghiệm.

## Chiến lược MVP vs Nghiên cứu

1. **MVP (Phase 06):** VLM API có cấu trúc JSON + khớp DB dinh dưỡng + hiệu chỉnh thủ công.
2. **Nâng cao & Nghiên cứu (Phases 07–08):** YOLO Segmentation + Depth Estimation + Multi-Angle + thí nghiệm E0–E14 (xem [[Model-Evaluation]]).

Liên kết: [[Food-Detection]] · [[Food-Segmentation]] · [[Portion-Estimation]] · [[Depth-Estimation]] · [[ADR-002-AI-Pipeline]]
