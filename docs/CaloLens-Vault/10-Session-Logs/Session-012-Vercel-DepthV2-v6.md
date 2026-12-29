---
title: Session 012 — CaloLens v6 Vercel Deployment & Depth Anything V2
status: completed
phase: phase-12
created: 2026-12-28
updated: 2026-12-28
tags:
  - session-log
  - vercel
  - depth-estimation
  - hugging-face
  - e2e-testing
dependencies:
  - Current-Progress
  - Session-011-Multi-Model-AI-Lab-v5
related_files:
  - ai/inference/depth_estimation_benchmark.py
  - ai/evaluation/depth_benchmark.json
  - deploy/vercel/build_vercel.py
  - deploy/cloudflare/assets/index.html
  - deploy/cloudflare/build_worker.py
verification_status: verified
---

# Session 012 — CaloLens v6 (Depth Anything V2 + Vercel Live WebP + Real Photo Upload E2E)

## Mục tiêu phiên
1. Bổ sung **mô hình thứ 5 từ Hugging Face** đúng kiến trúc CaloLens: **Monocular Relative Depth Estimation** (`depth-anything/Depth-Anything-V2-Small-hf`, Apache-2.0).
2. Triển khai lên **nền tảng Vercel** (`https://calolens-v6.vercel.app`) phục vụ **4 ảnh `.webp` món Việt thật + 4 bản đồ độ sâu `*_depth.webp` thật** qua Edge CDN (không fallback SVG) + Serverless API Node 24 (`POST /api/v1/images/qc` kiểm tra **magic bytes** thật).
3. Chạy kiểm thử đầu-cuối thật bằng **Edge headless CDP**: tải thật file `datasets/demo_samples/com_tam_suon_trung.jpg` (796 KB) vào `<input type="file">`, kiểm tra pixel QC + round-trip API + chụp và soi 7 ảnh PNG.

## Kết quả thực đo Depth Anything V2 Small (CPU, `ai/.venv`)
- Script: `ai/inference/depth_estimation_benchmark.py` (`load = 11.47s`, `metric_scale_calibrated = false`)
- `com_ga_tra_sua.jpg` → `com_ga_tra_sua_depth.webp` (`6,534 B`, `1,225.2 ms`, `mean=0.191`, `std=0.148`, `6` regions; ống hút trên ly trà sữa nổi rõ màu cam/lime trên mặt bàn).
- `com_tam_suon_trung.jpg` → `com_tam_suon_trung_depth.webp` (`9,024 B`, `1,096.0 ms`, `mean=0.367`, `std=0.159`, `6` regions).
- `mi_quang.jpg` → `mi_quang_depth.webp` (`15,598 B`, `776.9 ms`, `mean=0.354`, `std=0.233`, `6` regions; bánh tráng nướng và vành tô nổi cao nhất).
- `pho_bo.jpg` → `pho_bo_depth.webp` (`13,398 B`, `1,116.7 ms`, `mean=0.321`, `std=0.207`, `6` regions).

## Nâng cấp UI/API CaloLens v6
- **AI Lab (5 model Apache-2.0):** thêm bộ chuyển `◧ So sánh Depth | 🌈 Depth Map | 🎯 BBox DINO` với **split-slider kéo trực tiếp** giữa ảnh `.webp` thật và bản đồ độ sâu Depth Anything V2, kèm thanh đo độ nổi tương đối (`elevation_vs_bg_p15`) hợp nhất Grounding DINO × Depth và cảnh báo rõ *không phải cm/g tuyệt đối*.
- **Upload QC Studio (`#scan-pane-camera`):** hỗ trợ kéo-thả ảnh, dải nút **thử nhanh 4 ảnh món Việt thật**, tính 4 chỉ số Canvas (`Laplacian var`, `mean L`, `% cháy sáng`, `% quá tối`) và gọi **`POST /api/v1/images/qc`** kèm 16 byte header base64 xác thực magic bytes (`FF D8 FF`, `89 50 4E 47`, `RIFF...WEBP`).
- **Vercel Deployment:** `deploy/vercel/build_vercel.py` → `deploy/vercel/dist/` (`377 KB` tổng cộng, 19 file). URL: **`https://calolens-v6.vercel.app`**.

## Kiểm thử & xác minh
- **HTTP/Binary & API (46 assertions):** `100% PASS` — 8/8 file `.webp` trả `200 OK`, `image/webp`, khớp byte-for-byte & `RIFF/WEBP`; `/api/v1/ai/lab` trả `models_count: 5`; `/api/v1/images/qc` phân biệt đúng `pass` / `rejected` (giả mạo magic bytes, `200×200`) / `usable_with_warnings` (tối + mờ).
- **Edge Headless CDP E2E (tải thật `com_tam_suon_trung.jpg`):** `100% PASS` (`Server QC: ✓ ĐẠT CHUẨN`, `naturalWidth=1152`, `0` console error, `0` failed HTTP request). Đã xem 7 ảnh PNG và sửa thêm nhãn top-bar cũ (`v5 · 4-Model` → `v6 · 5-Model`).
- **`ruff check`:** `All checks passed!` (sau khi sửa 5 cảnh báo `RUF046` ở `depth_estimation_benchmark.py`).
- **`pytest backend/tests -q`:** `67 passed, 1 warning in 12.44s`.
- **`scripts/verify_cloudflare_preview.py`:** `15/15` routes `200 OK`, `156/156` DOM IDs, `100%` parity Python↔JS.

## Lưu ý trung thực
- Độ sâu đơn ảnh (Depth Anything V2) chỉ mang tính **tương đối** (không có tỉ lệ cm/g nếu chưa có vật chuẩn).
- Không có `GEMINI_API_KEY`, `HF_TOKEN`, Flutter SDK, hay Supabase CLI trên máy — endpoint `POST /api/v1/images/qc` chạy fail-closed, không bịa nhãn món ăn.
- Một lần chạy `vercel deploy` thiếu liên kết `.vercel/` đã tạo nhầm project tạm `endenkos-projects/dist` (có thể xóa trong dashboard Vercel nếu không dùng); bản chính luôn là **`https://calolens-v6.vercel.app`**.
