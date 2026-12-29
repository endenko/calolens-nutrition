---
title: ADR-004 — Privacy, Security & Data Governance
status: accepted
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - adr
  - privacy
  - security
dependencies:
  - Security-Policies
related_files:
  - AGENTS.md
  - .env.example
  - apps/mobile/lib/core/config/app_config.dart
verification_status: reviewed
---

# ADR-004: Privacy, Security & Data Governance

- **Trạng thái:** Accepted
- **Bối cảnh:** Ứng dụng xử lý ảnh bữa ăn và thông tin dinh dưỡng cá nhân nên có yêu cầu bảo mật cao.
- **Quyết định:**
  - Mọi khóa bí mật (`SUPABASE_SERVICE_ROLE_KEY`, AI API keys, `USDA_FDC_API_KEY`) chỉ ở backend.
  - Ảnh cá nhân lưu trong private storage buckets và truy cập qua temporary signed URLs.
  - Không upload toàn bộ thư viện ảnh thiết bị; chỉ xử lý ảnh người dùng chủ động chọn.
  - Không dùng ảnh/dữ liệu cá nhân để huấn luyện mô hình chung nếu không có sự đồng ý rõ ràng (`user_consents`).
  - Hỗ trợ xuất dữ liệu và xóa tài khoản.
- **Hệ quả:** Giảm thiểu rủi ro rò rỉ khóa và bảo đảm quyền riêng tư người dùng ngay từ kiến trúc gốc.

Liên kết: [[Security-Policies]] · [[Non-Functional-Requirements]]
