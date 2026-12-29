---
title: Session 018 — CaloLens v1.2 (WHO Micronutrients, Print/PDF Report, Weekly Share, Water Reminder & Storage Integrity)
status: completed
phase: phase-12
created: 2026-12-28
updated: 2026-12-28
tags:
  - session-log
  - reports
  - micronutrients
  - reminders
  - dark-mode
  - vercel
dependencies:
  - Current-Progress
  - Session-017-WeightTracker-Assistant-v1.1
related_files:
  - deploy/cloudflare/assets/index.html
  - deploy/vercel/build_vercel.py
  - scripts/verify_cloudflare_preview.py
  - graphify-out/graph.json
verification_status: verified
---

# Session 018 — CaloLens v1.2

## Nâng cấp chính
1. **Ngưỡng tham khảo vi chất WHO (`#st-micro-goals` trong `#tab-stats`):**
   - Thanh tiến độ cho `Chất xơ (≥ mục tiêu cá nhân)`, `Đường tự do (< 50 g/ngày WHO)`, `Natri (< 2.000 mg/ngày WHO)`.
   - Ghi rõ tỷ lệ ngày có dữ liệu `(Xn/spanDays)` và giữ `Thiếu dữ liệu` thay vì ép `null` thành `0`; kèm nhãn chữ song song với màu sắc (*Đạt tham khảo* / *Trong ngưỡng* / *Còn thiếu* / *Vượt*).
2. **Báo cáo in / PDF & Chia sẻ thực đơn tuần (`#btn-print-report`, `#btn-print-report-prof`, `#btn-share-week`):**
   - `buildPrintableReportHtml()` tạo báo cáo HTML độc lập chuẩn in/PDF (có KPI kỳ, vi chất thực đo, cân nặng, bảng chi tiết từng ngày, tuyên bố phi y tế). Tự fallback tải `.html` nếu trình duyệt chặn popup.
   - `buildWeeklySummaryText(7)` xuất thực đơn 7 ngày dạng Markdown để chia sẻ (`navigator.share`) hoặc sao chép clipboard.
3. **Nhắc uống nước cục bộ (`#prof-water-rem` + `#water-rem-banner`):**
   - Chọn chu kỳ `Tắt / 60 / 90 / 120 phút` ở tab `Cá nhân`; hiện banner nhắc trong app trên `Trang chủ` kèm `+250 ml` và `Để sau` (hoãn 30 phút); gọi `Notification` API khi người dùng cấp quyền (ghi chú trung thực chỉ chạy khi tab/PWA đang mở).
4. **Lưu trữ Offline & Kiểm tra toàn vẹn dữ liệu (`#prof-storage-info`, `#btn-integrity-check`):**
   - Hiển thị dung lượng `localStorage` (`KB`), số ngày/món đã ghi, số bản ghi cân nặng, combo đã lưu.
   - Nút quét & dọn bản ghi bữa ăn trùng lặp chính xác.
5. **Sửa lỗi tương phản Dark Mode:**
   - Tiêu đề `💡 Trợ lý dinh dưỡng (dữ liệu thật)` đổi từ inline `color:var(--forest)` sang class `.assistant-title` (`var(--lime)` ở Dark Mode).
6. **Cập nhật hướng dẫn nhanh:** `Hướng dẫn CaloLens v1.2`.
7. **Deploy CaloLens v1.2 live:** `https://calolens-v6.vercel.app` (`version 1.2.0`, `schema 0.7.0`, `sw.js` `calolens-pwa-v12`, đã dọn `.env.local`).

## Kiểm thử
- **Live Vercel v1.2 E2E (`verify_live_v12.mjs`):** `/health v1.2.0`, `170` foods, WHO micro bars hiển thị đúng `(7/7n)`, `(4/7n)`, `(1/7n)`, printable report HTML `3,008` bytes có disclaimer phi y tế, Markdown thực đơn tuần đúng, Dark Mode assistant title = `rgb(200, 242, 104)`, banner nhắc uống nước bật khi quá hạn & tắt khi hoãn, integrity check dọn trùng `5 -> 4`, storage info `11.5 KB · 7 ngày · 31 món`, **`0` JS runtime errors**. Đã kiểm tra ảnh `v12_stats_micros_actions.png`, `v12_stats_dark_assistant.png`, `v12_home_water_reminder.png`, `v12_profile_storage.png`.
- **`verify_cloudflare_preview.py`:** `218/218` DOM IDs (`0` missing), `15/15` routes `200 OK`, `100%` parity.
- **`ruff check`:** `All checks passed!`.
- **Graphify (`scripts/update_graph.ps1`):** `2,135` nodes, `4,584` edges, `139` communities (`0` missing/dangling/collapsed edges, `2` self-loops).

## Hạn chế báo cáo trung thực
- Nhắc uống nước cục bộ dùng Web Notification / in-app banner nên chỉ kích hoạt khi tab hoặc PWA đang mở (không có Push server nền).
- Chưa gắn project Supabase (chưa có URL/anon key) nên toàn bộ dữ liệu vẫn lưu cục bộ (`localStorage`).
- Các ngưỡng WHO và chỉ số BMI chỉ mang tính tham khảo phi y tế.
