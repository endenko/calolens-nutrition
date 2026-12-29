---
title: Non-Functional Requirements
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - requirements
  - nfr
dependencies:
  - Product-Requirements
related_files:
  - docs/CaloLens-Vault/02-Architecture/Deployment-Architecture.md
  - docs/CaloLens-Vault/04-Database/Security-Policies.md
verification_status: reviewed
---

# Non-Functional Requirements

- **Hiệu năng & trải nghiệm:** Phản hồi UI mượt 60fps; cập nhật phép tính dinh dưỡng cục bộ ngay lập tức khi chỉnh khẩu phần; hiển thị trạng thái thực tế (`loading`, `empty`, `offline`, `error`) và không giả mạo phần trăm tiến độ.
- **Độ chính xác & tái lập:** Phép tính dinh dưỡng dùng `Decimal` (backend) / `numeric` (PostgreSQL); lưu nutrition snapshot cho `meal_items` đã xác nhận.
- **Offline-first:** Drift + SQLite lưu toàn bộ nhật ký, món ăn yêu thích và lịch sử gần đây; đồng bộ an toàn khi có mạng.
- **Bảo mật & riêng tư:** RLS cho toàn bộ dữ liệu cá nhân; private storage buckets + signed URLs; không bao giờ chứa `SERVICE_ROLE_KEY` hoặc AI API key trong Flutter; không dùng ảnh cá nhân huấn luyện mô hình nếu thiếu đồng ý (`user_consents`).
- **Khả năng tiếp cận:** Hỗ trợ Light/Dark mode, độ tương phản văn bản đạt chuẩn, không truyền đạt trạng thái chỉ bằng màu sắc, touch target tối thiểu 48dp, hỗ trợ đầy đủ dấu tiếng Việt (`Be Vietnam Pro` / `Inter`).
- **Khả năng bảo trì & mở rộng:** Tách biệt rõ `apps/mobile/`, `backend/`, `ai/`, `database/`; thay đổi VLM provider không phải viết lại backend.
- **Kiểm soát chi phí AI:** Giới hạn upload, rate limiting, cache kết quả, nén ảnh phía client trước khi gửi phân tích.

Liên kết: [[Security-Policies]] · [[ADR-004-Privacy]] · [[Deployment-Architecture]]
