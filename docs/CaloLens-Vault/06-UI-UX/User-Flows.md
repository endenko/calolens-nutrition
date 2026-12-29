---
title: User Flows
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - ui-ux
  - flows
dependencies:
  - Screen-Inventory
related_files:
  - docs/CaloLens-Vault/06-UI-UX/Design-System.md
verification_status: reviewed
---

# User Flows

## Luồng chính: Chụp ảnh → Nhận diện → Làm rõ → Xác nhận → Lưu nhật ký

```mermaid
flowchart LR
    Home["Home Dashboard"] --> Cam["AI Camera Scanner"]
    Cam --> QC["Image Quality Check"]
    QC --> Proc["AI Processing"]
    Proc --> Res["Food Detection Result"]
    Res --> Clar["AI Clarification (Optional)"]
    Clar --> Adj["Portion Adjustment"]
    Res --> Adj
    Adj --> Conf["Meal Confirmation"]
    Conf --> Diary["Daily Food Diary"]
```

## Luồng dự phòng (Offline / Lỗi mạng / Barcode / OCR)

- Không nhận diện được / lỗi mạng → thử lại, chụp góc khác hoặc nhập thủ công.
- Sản phẩm đóng gói → Barcode Scanner → nếu không có dữ liệu thì chuyển sang Nutrition Label OCR hoặc nhập tay.
- Guest Mode → lưu SQLite → khi đăng ký tài khoản chạy migration có kiểm tra chống trùng.

Liên kết: [[Screen-Inventory]] · [[Functional-Requirements]]
