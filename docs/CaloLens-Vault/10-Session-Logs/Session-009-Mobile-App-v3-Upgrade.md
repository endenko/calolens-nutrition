---
title: Session 009 — Mobile App v3 Tailored Upgrade & Live Deploy
status: completed
phase: phase-12
created: 2026-12-28
updated: 2026-12-28
tags:
  - session-log
  - mobile-ui
  - cloudflare
  - v3
dependencies:
  - Current-Progress
  - Session-008-Deep-Catalog-134-And-Bugfixes
related_files:
  - deploy/cloudflare/assets/index.html
  - deploy/cloudflare/build_worker.py
  - deploy/cloudflare/worker.js
  - scripts/verify_cloudflare_preview.py
verification_status: verified
---

# Session 009 — Mobile App v3 Tailored Upgrade & Live Deploy

## Mục tiêu
Nâng cấp giao diện di động **CaloLens** lên **v3** bám sát 3 mockup người dùng gửi và bổ sung các tính năng cá nhân hóa thực dụng cho người dùng Việt Nam, đồng thời đồng bộ lại `build_worker.py` thành nguồn sự thật duy nhất và kiểm thử parity với backend Python.

## Đã hoàn thành
1. **Local Full v3 Bundle (`deploy/cloudflare/assets/index.html`, `deploy/cloudflare/build_worker.py`):**
   - Tích hợp **4 ảnh món Việt thật (WebP)** (`mi_quang.webp`, `com_tam_suon_trung.webp`, `pho_bo.webp`, `com_ga_tra_sua.webp`) kèm **viền phân vùng SVG lime phát sáng** và ghim tọa độ chính xác.
   - Đọc trực tiếp các bảng hệ số làm rõ từ `backend/app/services/clarification_engine.py` để Worker khớp 1:1 với Python.
   - Bổ sung giao diện chụp **2 góc (góc trên + góc nghiêng 45°)**, **Canvas Pixel QC**, **Stacked Macro Bar Chart**, **Thống kê `Tuần | Tháng | Năm` + streak**, **Ruler slider có vạch chia**, **Combo nhanh**, **Cảnh báo dị ứng / sở thích ăn uống**, **Kiểm tra Atwater trực tiếp**, **Xuất CSV UTF-8 BOM cho Excel**, **Khôi phục JSON gộp chống trùng**.
2. **Script kiểm thử tự động (`scripts/verify_cloudflare_preview.py`):**
   - `node --check` PASS cho cả inline `<script>` trong `assets/index.html` và `worker.js`.
   - Kiểm tra **146/146 DOM IDs**, **15/15 Worker routes** trả `200 OK`, tìm kiếm đồng âm (`bò` ≠ `bơ`), **parity tuyệt đối** với `calculate_food_macros` & `convert_serving_to_grams` (gồm cả `edible_basis="whole"` cho trái cây nhiệt đới và giữ nguyên `null`), và `clarify` (`trà sữa 50% -> 442g`, `phở bò không nước -> 440g`).
   - `ruff check` PASS cho `build_worker.py` và `verify_cloudflare_preview.py`.
3. **Live Deploy lên Cloudflare Workers (`calolens-preview.endergaming134.workers.dev`):**
   - Patch trực tiếp và deploy **CaloLens Preview v3** (`version: 0.3.0`, `etag: c454b0bbc15a506d08989555b738832f5e6966ad707aba59ebc96dc03594c4ed`, `170,136` bytes, **11 features**).
   - Xác minh toàn bộ 11 endpoint live `200 OK` + tải inline `<script>` bản live chạy `node --check` PASS + xác minh `vn_sau_rieng 300g whole = 96 g -> 141.1 kcal (sodium=None)` và `vn_tra_sua 50% = 442 g -> 353.6 kcal`.
   - Đã xóa temporary KV namespace `7bf2c4304ccc451da52fbe12ef99b8c4`.

## Giới hạn trung thực
- Bản live deploy qua Cloudflare MCP text-only hiện dùng **vector SVG maps** cho 4 món mẫu để tránh rủi ro lỗi byte khi truyền 104 KB base64 WebP qua LLM tokens; bản local `deploy/cloudflare/worker.js` (`314 KB`) đã nhúng sẵn **4 ảnh WebP thật** — chạy `npx wrangler deploy` sau khi đăng nhập Wrangler để đẩy 4 ảnh thật lên live.
- Chưa cài `GEMINI_API_KEY` nên chụp ảnh thực tế chỉ chạy Canvas Pixel QC cục bộ và không bịa kết quả AI.
- Chưa cài Flutter SDK trên máy nên đây vẫn là bản **PWA mobile web**, chưa build APK/IPA native.

Liên kết: [[Current-Progress]] · [[Next-Actions]]
