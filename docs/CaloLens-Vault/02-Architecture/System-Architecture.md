---
title: System Architecture
status: approved
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - architecture
  - system
dependencies:
  - Product-Requirements
related_files:
  - backend/app/main.py
  - apps/mobile/lib/main.dart
  - ai/inference/interfaces.py
verification_status: reviewed
---

# System Architecture

CaloLens áp dụng kiến trúc **Mobile-first, Offline-capable, Modular Hybrid AI**, tách biệt rõ ứng dụng sản phẩm với module nghiên cứu AI.

## Sơ đồ tổng thể

```mermaid
flowchart TB
    Mobile["Flutter Mobile App (Riverpod, GoRouter, Dio)"]
    SQLite["SQLite Local Storage (Drift)"]
    Auth["Supabase Auth"]
    Backend["FastAPI Backend (/api/v1)"]
    AI["AI Inference Service (Hybrid)"]
    NutSvc["Nutrition Service (Decimal Engine)"]
    MealSvc["Meal Service"]
    YOLO["YOLO Segmentation"]
    VLM["Vision Language Model"]
    Portion["Portion & Depth Estimation"]
    OCR["OCR Engine"]
    ExtNut["External APIs (USDA FDC / Open Food Facts)"]
    PG["Supabase PostgreSQL (28 tables + RLS)"]
    Storage["Supabase Private Storage (Signed URLs)"]

    Mobile <--> SQLite
    Mobile <--> Auth
    Mobile <--> Backend
    Mobile -.->|Signed URL| Storage
    Backend --> AI
    Backend --> NutSvc
    Backend --> MealSvc
    AI --> YOLO
    AI --> VLM
    AI --> Portion
    AI --> OCR
    NutSvc --> ExtNut
    NutSvc --> PG
    MealSvc --> PG
    AI --> Storage
```

## Các luồng kiến trúc cốt lõi

1. **Authentication & Guest Migration:** Đăng nhập qua Supabase Auth (Email, Google, Apple khi cấu hình). Guest mode lưu cục bộ trong SQLite/Drift. Khi đăng ký, tiến trình migration đẩy bản ghi có `client_id` idempotent lên Supabase để chống trùng lặp.
2. **Private Food Image Storage:** Ảnh món ăn chỉ được upload lên private bucket khi người dùng chọn/chụp rõ ràng. Mọi quyền truy cập xem lại ảnh dùng temporary signed URLs có hạn ngắn.
3. **Offline Synchronization:** Drift/SQLite giữ bản sao cục bộ các bữa ăn đã xác nhận, món yêu thích và lịch sử tìm kiếm gần đây. Hàng đợi sync đẩy thay đổi khi có kết nối với chiến lược `updated_at` + idempotency key và không bao giờ ghi đè im lặng dữ liệu người dùng đã xác nhận.
4. **Cost Control:** Nén/resize ảnh phía client (giới hạn `MAX_UPLOAD_MB`), kiểm tra chất lượng ảnh trước khi gọi VLM, rate limiting (`RATE_LIMIT_PER_MINUTE`), cache kết quả barcode/food lookup, ưu tiên mô hình nhẹ ở giai đoạn đầu và tách worker Redis khi tải tăng.

Liên kết chi tiết: [[Mobile-Architecture]] · [[Backend-Architecture]] · [[AI-Architecture]] · [[Database-Architecture]] · [[Deployment-Architecture]] · [[ADR-001-Technology-Stack]]
