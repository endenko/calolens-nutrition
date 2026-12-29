---
title: Session 027 — CaloLens v2.2 Upgrade (UI Polish, AI Scan History, Daily Share, 57 Food-101 Mappings, README Refresh)
status: completed
phase: phase-12
created: 2026-12-29
updated: 2026-12-29
tags:
  - session-log
  - v2.2
  - ui-polish
  - ai-history
  - share
  - github
dependencies:
  - Session-026-PhoneRootCauseFix-v2.1-ONNX-q4
related_files:
  - deploy/cloudflare/assets/index.html
  - deploy/vercel/build_vercel.py
  - README.md
  - graphify-out/graph.json
verification_status: verified
---

# Session 027 — CaloLens v2.2.0

## Nâng cấp đã triển khai

1. **Sửa 2 điểm giao diện mobile phát hiện qua ảnh chụp màn hình v2.1:**
   - Rút gọn nút `#btn-run-real-ai` thành **`🤖 Nhận diện AI (ONNX q4)`** kèm `white-space: nowrap` để hiển thị gọn trên 1 dòng.
   - Tăng `padding-bottom` của `.screen-wrap` từ `98px` lên **`122px + var(--safe-b)`** để nút xanh chanh cuối màn Camera không bị thanh FAB giữa che khuất.
2. **Lịch sử quét AI gần đây (`aiScanHistory`, lưu cục bộ tối đa 8 mục):** Tự động ghi lại nhãn thật top-1, độ tin cậy %, phiên bản model (`q4`), thời gian và liên kết mở nhanh `Chọn & chỉnh` ngay dưới dải ảnh mẫu (có nút `Xóa`).
3. **Chia sẻ tóm tắt ngày hôm nay (`#btn-share-today` trên tab Nhật ký):** Dùng `navigator.share` (fallback `navigator.clipboard`), xuất tổng calo ước tính, nước, macro, danh sách món và tuyên bố phi y tế.
4. **Mở rộng `FOOD101_TO_VI`:** Từ 32 lên **`57` lớp Food-101** (`44` ID non-null đều kiểm chứng tồn tại trong `vietnamese_foods_seed.json`, `0` thiếu; các món ngọt/Âu chưa có giữ `null` trung thực).
5. **Làm mới `README.md` cho GitHub (`endenko/calolens-nutrition`):** Cập nhật live URL, link APK/AAB, benchmark `q4` thật, quy tắc kiến trúc và lệnh kiểm thử.
6. **Nâng phiên bản:** `version: 2.2.0`, `calolens-pwa-v22`.

## Kiểm thử & Triển khai

- `FOOD101_TO_VI` audit: `57` classes | `44` non-null mapped IDs | **`0` missing**.
- `verify_cloudflare_preview.py`: **`250/250` DOM IDs (`0` missing)**, `15/15` routes HTTP 200, `node --check` OK.
- `ruff check`: `All checks passed!`.
- `pytest backend/tests -q`: **`83 passed, 1 warning in 15.14s`**.
- Graphify: **`2,318` nodes, `4,764` edges, `146` communities**, `0` lỗi.
- Serena memory `current_status_and_limitations`: đã cập nhật lên `v2.2.0`.
