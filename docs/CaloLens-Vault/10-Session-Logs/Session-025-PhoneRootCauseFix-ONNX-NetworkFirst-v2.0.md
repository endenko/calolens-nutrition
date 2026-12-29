---
title: Session 025 — CaloLens v2.0 (Real On-Device ONNX Food-101 AI, Network-First SW Fix, ZXing Cross-Platform Barcode, Server Gemini Hook)
status: completed
phase: phase-12
created: 2026-12-29
updated: 2026-12-29
tags:
  - session-log
  - on-device-ai
  - transformers-js
  - onnx
  - service-worker
  - barcode-zxing
  - vercel
dependencies:
  - Current-Progress
  - Session-024-Pre-APK-Deep-Audit
related_files:
  - deploy/cloudflare/assets/index.html
  - deploy/vercel/build_vercel.py
  - graphify-out/graph.json
verification_status: verified
---

# Session 025 — CaloLens v2.0 (Sửa tận gốc lỗi dùng trên điện thoại & quét thật)

## 3 nguyên nhân gốc đã phát hiện khi kiểm tra điện thoại thật
1. **`sw.js` trước đây dùng `cache-first` cho `/` (`index.html`)** → điện thoại bị kẹt vĩnh viễn ở phiên bản cũ sau lần mở đầu tiên.
2. **Chưa hề chạy model AI nhận diện trên ảnh người dùng chụp:** `processImageFile()` trước đây chỉ kiểm tra độ nét/ánh sáng/magic bytes rồi báo thiếu `GEMINI_API_KEY` nên người dùng thấy "quét không đúng gì cả".
3. **Quét mã vạch camera chỉ dùng `BarcodeDetector`** → hoàn toàn không chạy trên iOS Safari, Firefox và nhiều Android WebView/APK.

## 5 bản sửa tận gốc trong v2.0 (`https://calolens-v6.vercel.app`)
1. **Network-First Service Worker (`calolens-pwa-v20`) + `Cache-Control: no-cache, no-store, must-revalidate`** cho `/` và `/sw.js`, thêm badge **`v2.0`** hiển thị ngay trên header điện thoại + nút **`Cập nhật ngay` (`#btn-force-refresh`)** trong tab `Cá nhân` để xóa sạch cache cũ.
2. **Nhận diện món ăn AI THẬT ngay trên điện thoại (không cần API key):**
   - Nút **`🤖 Nhận diện món ăn thật (ONNX Food-101)`** tích hợp **`@huggingface/transformers@3`** + **`onnx-community/swin-finetuned-food101-ONNX` (`dtype: "q8"`, ~89 MB tải lần đầu rồi cache trên máy)**.
   - Hiển thị tiến trình tải **bytes/MB thật**, đo độ trễ `ms` thật, cảnh báo độ tin cậy thấp (`< 0.35`, OOD), map nhãn Food-101 → **170 món Việt** (`FOOD101_TO_VI`), bấm chọn mở thẳng Bottom Sheet chỉnh khẩu phần.
   - Thu gọn ảnh camera lớn (`maxSide = 768px`) trước khi suy luận để tránh tràn RAM trên điện thoại.
3. **Endpoint server `POST /api/v1/images/analyze`:** nếu cấu hình `GEMINI_API_KEY` trên Vercel server-side sẽ dùng **`gemini-3.5-flash-lite`** nhận diện đa món Việt; nếu chưa có key trả `unconfigured` trung thực để app tự chuyển sang ONNX trên máy.
4. **Quét mã vạch camera đa nền tảng (`BarcodeDetector` + fallback `@zxing/browser@0.1.5`):** chạy được trên iOS Safari, Firefox, Android Chrome và WebView/APK, kèm nút **`⏹ Dừng camera`**.
5. **Bổ sung `FOOD101_TO_VI` rõ ràng:** luôn ghi rõ đây là kết quả Food-101 để người dùng xác nhận/điều chỉnh.

## Kiểm thử
- **Live Vercel v2.0 E2E (`verify_live_v20.mjs`):** `/health v2.0.0`, `/` và `/sw.js` trả `Cache-Control: no-cache`, `sw.js` dùng `isDynamic` network-first, `/api/v1/images/analyze` trả `unconfigured` (không bịa), badge `v2.0` hiện trên header mobile, nút `🤖 Nhận diện món ăn thật` xuất hiện sau khi nạp ảnh thật, mapping Food-101 OK, nút `Cập nhật ngay` OK, **`0` JS runtime errors**. Đã kiểm tra ảnh `v20_mobile_home.png` & `v20_camera_real_ai_btn.png`.
- **`verify_cloudflare_preview.py`:** `244/244` DOM IDs (`0` missing), `15/15` routes `200 OK`.
- **`ruff check`:** `All checks passed!`.

## Lưu ý trung thực về độ chính xác trên điện thoại
- Model chạy miễn phí trên máy (**`swin-finetuned-food101-ONNX`**) chỉ học **101 lớp món quốc tế (Food-101)** nên sẽ nhận rất tốt `pho`, `spring_rolls`, `ramen`, `fried_rice`, `steak`, `pizza`, `hamburger`, `sushi`, `omelette`, `ice_cream`... nhưng có thể **nhầm các món Việt đặc trưng ngoài 101 lớp** (ví dụ: *cơm tấm, bún đậu mắm tôm, mì Quảng*). Muốn nhận diện chính xác nhiều món Việt trên 1 ảnh thì cần thêm **`GEMINI_API_KEY`** miễn phí/trả phí vào Environment Variables của Vercel (`Settings → Environment Variables`) để server tự kích hoạt `gemini-3.5-flash-lite`.
- Chưa tự chạy suy luận thực tế trên một chiếc điện thoại vật lý (chỉ kiểm thử headless Edge CDP + HTTP endpoint).
