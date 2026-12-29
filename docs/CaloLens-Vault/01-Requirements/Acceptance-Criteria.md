---
title: Acceptance Criteria
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - requirements
  - acceptance-criteria
dependencies:
  - Functional-Requirements
  - Non-Functional-Requirements
related_files:
  - docs/CaloLens-Vault/08-Testing/Test-Plan.md
verification_status: reviewed
---

# Acceptance Criteria

- **Phase 01 (Nền tảng):** Git repo khởi tạo; cấu trúc thư mục đầy đủ; FastAPI `/health`, `/ready`, OpenAPI, `X-Request-ID`, `501` envelope và unit tests chạy `PASS`; Obsidian Vault 67 tài liệu có đủ frontmatter & 0 broken WikiLinks; Serena kích hoạt & lưu memories; Graphify tạo `graph.json` và qua health check.
- **Độ chính xác dinh dưỡng:** Mọi giá trị thiếu giữ `null`/`None`; mọi đơn vị `ml` phải có `density_g_per_ml` mới đổi sang `g`; không double-count món chính và thành phần.
- **An toàn xác nhận:** Dự đoán AI không xuất hiện trong `meals` nếu người dùng chưa bấm xác nhận (`POST /api/v1/scans/{scan_id}/confirm` idempotent).
- **Bảo mật dữ liệu:** Test RLS với 2 tài khoản độc lập chứng minh người dùng A không thể đọc/sửa/xóa bữa ăn hoặc ảnh của người dùng B.
- **Thống kê trung thực:** Ngày chưa ghi chép bữa ăn không bị tính là `0 kcal` trong trung bình tuần/tháng.
- **Phát hành:** Mọi phase chỉ được đánh dấu `completed` khi có bằng chứng chạy kiểm thử thực tế.

Liên kết: [[Test-Plan]] · [[Phase-01]] · [[Phase-12]]
