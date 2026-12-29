---
title: Current Progress
status: active
phase: phase-12
created: 2026-12-27
updated: 2026-12-28
tags:
  - home
  - progress
dependencies:
  - Phase-01
  - Phase-12
related_files:
  - backend/app/main.py
  - apps/mobile/lib/main.dart
  - database/migrations/0001_initial_schema.sql
  - ai/evaluation/metrics.py
  - deploy/cloudflare/build_worker.py
  - deploy/cloudflare/assets/index.html
  - scripts/verify_cloudflare_preview.py
  - graphify-out/graph.json
verification_status: verified
---

# Current Progress

- **Trạng thái tổng thể:** Đã triển khai toàn bộ mã nguồn từ [[Phase-01]] → [[Phase-12]] theo yêu cầu người dùng.
- **Xác minh thực tế ngày `2026-12-30` (CaloLens v2.6.0 — So sánh 2 món, Xóa ngày + Hoàn tác, JSON Merge an toàn, 100 Tests):**
  - **Live Vercel Production v2.6.0:** `https://calolens-v6.vercel.app` (`version: 2.6.0`, `calolens-pwa-v26`, **`170 món / 16 nhóm`**, **`9` chế độ quét**, thêm `⚖️ So sánh 2 món`, nút `Xóa ngày` + Hoàn tác 5s, merge-safe `inp-import` cho `customFoods`/`favorites`/`barcodeCache`/`aiScanHistory`, sửa text cũ `CaloLens v7` trong `#btn-bell`).
  - **GitHub Repository:** `https://github.com/endenko/calolens-nutrition` (nhánh `main`).
  - **Kiểm thử:** `verify_cloudflare_preview.py` **`277/277` DOM IDs**, `ruff` `All checks passed!`, `pytest` **`100 passed`**. Chi tiết: [[Session-031-Upgrade-v2.6-Comparator-UndoDay-JsonMerge]].
- **Xác minh thực tế ngày `2026-12-30` (CaloLens v2.5.0 — Thư viện món cá nhân, Lọc Nhật ký, Yêu thích 1 chạm, Sắp xếp 170 món, Thẻ dinh dưỡng, Nước TB & Fix Stats):**
  - **Live Vercel Production v2.5.0:** `https://calolens-v6.vercel.app` (`version: 2.5.0`, `calolens-pwa-v25`, **`170 món / 16 nhóm`**, sửa lỗi nút `data-qdelta` chèn nhầm trên `#tab-stats`, thêm `customFoods`, `#diary-search-inp`, `#home-fav-wrap`, `#st-water-insights`, `#search-sort`, `#sh-tags`).
  - **GitHub Repository:** `https://github.com/endenko/calolens-nutrition` (nhánh `main`).
  - **Kiểm thử:** `verify_cloudflare_preview.py` **`267/267` DOM IDs**, `ruff` `All checks passed!`, `pytest` **`96 passed`**. Chi tiết: [[Session-030-BigUpdate-v2.5-CustomFoods-Filter-Tags]].
- **Xác minh thực tế ngày `2026-12-30` (CaloLens v2.4.0 — Offline Barcode Cache, Nước tùy chỉnh, Thanh % Macro & nút `±10/±50`):**
  - **Live Vercel Production v2.4.0:** `https://calolens-v6.vercel.app` (`version: 2.4.0`, `calolens-pwa-v24`, **`170 món / 16 nhóm`**, thêm `barcodeCache` 30 mục + chip tra cứu gần đây + fallback ngoại tuyến, ô nhập nước tùy chỉnh `10–5000 ml`, thanh `%` Atwater `Đạm/Carb/Béo` & nút `−50/−10/+10/+50` trong Bottom Sheet).
  - **GitHub Repository:** `https://github.com/endenko/calolens-nutrition` (nhánh `main`).
  - **Kiểm thử:** `verify_cloudflare_preview.py` **`259/259` DOM IDs**, `ruff` `All checks passed!`, `pytest` **`92 passed`**. Chi tiết: [[Session-029-Upgrade-v2.4-BarcodeCache-Water-MacroBar]].
- **Xác minh thực tế ngày `2026-12-29` (CaloLens v2.3.0 — Xoay/Cắt 1:1, Fix OCR TT-BYT `bột đường`, Dark Mode, 89 Tests):**
  - **Live Vercel Production v2.3.0:** `https://calolens-v6.vercel.app` (`version: 2.3.0`, `calolens-pwa-v23`, **`170 món / 16 nhóm`**, thêm `↻ Xoay 90° / ✂ Cắt vuông 1:1 / ↺ Gốc`, sửa lỗi thật `sugar_g` bắt nhầm `bột đường` trong OCR TT-BYT cả Python & JS, sửa màu Dark Mode `var(--warn-text)`, `Escape` đóng modal, xóa ảnh 45°, thêm `test_v23_integrity.py`).
  - **GitHub Repository:** `https://github.com/endenko/calolens-nutrition` (nhánh `main`).
  - **Kiểm thử:** `verify_cloudflare_preview.py` **`254/254` DOM IDs**, `ruff` `All checks passed!`, `pytest` **`89 passed`**, Graphify **`2,330` nodes / `4,786` edges**. Chi tiết: [[Session-028-DeepUpgrade-v2.3-RotateCrop-OCR-TTBYT]].
- **Xác minh thực tế ngày `2026-12-29` (CaloLens v2.2.0 — UI Polish, AI Scan History, Daily Share, 57 Food-101 Mappings, GitHub Push):**
  - **Live Vercel Production v2.2.0:** `https://calolens-v6.vercel.app` (`version: 2.2.0`, `calolens-pwa-v22`, **`170 món / 16 nhóm`**, nút 1 dòng `🤖 Nhận diện AI (ONNX q4)`, tăng padding đáy chống che bởi FAB, thêm **Lịch sử quét AI gần đây** lưu cục bộ 8 mục, nút **Chia sẻ hôm nay** trên Nhật ký, mở rộng `FOOD101_TO_VI` lên **`57` lớp / `44` ID hợp lệ (`0` thiếu)**, cập nhật `README.md`).
  - **GitHub Repository:** `https://github.com/endenko/calolens-nutrition` (nhánh `main`).
  - **Kiểm thử:** `verify_cloudflare_preview.py` **`250/250` DOM IDs**, `ruff` `All checks passed!`, `pytest` **`83 passed`**, Graphify **`2,318` nodes / `4,764` edges**. Chi tiết: [[Session-027-Upgrade-v2.2-AIHistory-Share-UI]].
- **Xác minh thực tế ngày `2026-12-29` (CaloLens v2.1.0 — Fix triệt để Camera DOM, ONNX `q4`, `FOOD101_TO_VI`, ZXing cleanup):**
  - **Live Vercel Production v2.1.0:** `https://calolens-v6.vercel.app` (`version: 2.1.0`, `schema: 0.7.0`, `calolens-pwa-v21`, **`170 món / 16 nhóm`**, sửa lỗi `processImageFile`/`resetCameraBox` xóa mất `#cam-live-video`, chuyển AI trên máy từ `q8` 89 MB sang **`q4` 57.6 MB** chạy **cold 12.0–14.6s / warm 2.1–3.0s**, sửa 8 ID lỗi trong `FOOD101_TO_VI` → **`28/28` hợp lệ**, gom `stopBarcodeCamera()`, thêm `reader.onerror`/`imgEl.onerror` + `numThreads=1` fallback).
  - **Kiểm thử:** `verify_live_v21.mjs` PASS (`0` JS error, `Phở bò → pho 86.2%`, `Cơm tấm → pork_chop 47.2%`), `verify_cloudflare_preview.py` **`247/247` DOM IDs**, `ruff` `All checks passed!`, `pytest` **`83 passed`**, Graphify **`2,308` nodes / `4,758` edges**. Chi tiết: [[Session-026-PhoneRootCauseFix-v2.1-ONNX-q4]].
- **Xác minh thực tế ngày `2026-12-29` (CaloLens v2.0 — Root-Cause Phone Fix: Network-First SW, Real On-Device ONNX Food-101 AI, ZXing Barcode, Server Gemini Hook):**
  - **Live Vercel Production v2.0:** `https://calolens-v6.vercel.app` (`version: 2.0.0`, `schema: 0.7.0`, **`170 món / 16 nhóm`**, sửa lỗi kẹt cache `sw.js` sang **network-first + `no-cache` headers**, thêm badge `v2.0` trên header mobile & nút `Cập nhật ngay`, tích hợp **AI nhận diện THẬT trên máy** `@huggingface/transformers@3` + `onnx-community/swin-finetuned-food101-ONNX (q8)`, hook `POST /api/v1/images/analyze` đọc `GEMINI_API_KEY` server-side, fallback **`@zxing/browser`** quét mã vạch trên iOS/Android WebView).
  - **Kiểm thử:** `verify_live_v20.mjs` PASS (`0` JS error), `verify_cloudflare_preview.py` **`244/244` DOM IDs**, `ruff` **`All checks passed!`**. Chi tiết: [[Session-025-PhoneRootCauseFix-ONNX-NetworkFirst-v2.0]].
- **Xác minh thực tế ngày `2026-12-29` (Native Flutter `apps/mobile/` Offline-First Upgrade):**
  - Đã đóng gói **170 món Việt** (`assets/data/vietnamese_foods_seed.json`), **10 ảnh WebP**, **3 PNG icons** vào `apps/mobile/assets/`, trỏ `app_config.dart` tới `https://calolens-v6.vercel.app/api/v1`, thêm `OfflineFoodCatalog` + `LocalMealStore` (`shared_preferences`), nâng cấp `FoodSearchScreen` (Bottom Sheet chỉnh khẩu phần lưu offline) & `HomeDashboardScreen` (nước + nhật ký offline).
  - Thêm `scripts/build_native_flutter_apk.ps1` (Docker / Flutter SDK). Chưa biên dịch được `.apk` Flutter gốc (~30–55 MB) vì máy thiếu Flutter SDK và Docker Desktop đang tắt (chỉ mới audit tĩnh, chưa chạy `flutter analyze`). Chi tiết: [[Session-023-Native-Flutter-Offline-Bundle]].
- **Xác minh thực tế ngày `2026-12-29` (CaloLens v1.6 — Live Camera, Offline Calc/Search Engine, API Pre-cache, 1-Day Allergy-Safe Meal Planner & APK Size Audit):**
  - **Live Vercel Production v1.6:** `https://calolens-v6.vercel.app` (`version: 1.6.0`, `schema: 0.7.0`, **`170 món / 16 nhóm`**, camera trực tiếp `getUserMedia` + đổi trước/sau, engine tính/tìm offline parity Python, `sw.js` `calolens-pwa-v16` pre-cache cả 6 JSON API cốt lõi, gợi ý thực đơn 1 ngày lọc dị ứng + nạp 1 chạm, audit `scripts/audit_repo_and_ai_footprint.py`).
  - **Kiểm thử:** `verify_live_v16.mjs` PASS (`0` JS error), `verify_cloudflare_preview.py` **`241/241` DOM IDs**, `ruff` **`All checks passed!`**, Graphify **`2,243 nodes / 4,703 edges / 134 communities`**. Chi tiết: [[Session-022-OfflineEngine-LiveCam-DayPlan-v1.6]].
- **Xác minh thực tế ngày `2026-12-29` (CaloLens v1.5 — Full CH Play Asset Package, Undo Delete, Deep Links, Dark Mode Fix & 47-Point Audit):**
  - **Live Vercel Production v1.5:** `https://calolens-v6.vercel.app` (`version: 1.5.0`, `schema: 0.7.0`, **`170 món / 16 nhóm`**, hoàn tác xóa 5 giây, deep-link `/?tab=scan&mode=barcode`, `4` phím tắt Android, `og:image` + `robots.txt` + `sitemap.xml`, sửa `7` lỗi tương phản Dark Mode & tách nhãn ghim *Cơm tấm*).
  - **Hồ sơ CH Play đầy đủ (`deploy/android/play_store_assets/`):** `feature-graphic-1024x500.png`, **6 screenshots `780×1688`**, `PLAY_STORE_LISTING.md` (khớp `/privacy` & bảng Data Safety). APK/AAB đã ký (`v1.3.0`, SHA-256 khớp live `assetlinks.json`) tự động chạy giao diện v1.5.0 qua TWA.
  - **Kiểm thử:** `verify_full_v15.mjs` **`47/47 PASS`** (`0` JS error, `0` failed HTTP, `0` overflow `390×844`), `verify_cloudflare_preview.py` **`233/233` DOM IDs**, `ruff` **`All checks passed!`**. Chi tiết: [[Session-021-CHPlay-Package-FullAudit-v1.5]].
- **Xác minh thực tế ngày `2026-12-29` (CaloLens v1.4 — Privacy Policy `/privacy`, 3-Step Onboarding, Duplicate Meal & Notes, Full 10-Depth Offline Cache):**
  - **Live Vercel Production v1.4:** `https://calolens-v6.vercel.app` (`version: 1.4.0`, `schema: 0.7.0`, **`170 món / 16 nhóm`**, trang `/privacy` song ngữ VI/EN cho Google Play Data Safety, onboarding 3 bước có nút Bỏ qua, 8 phím tắt nhanh trên Home, nút `Ăn lại` & hiển thị ghi chú `📝`, `sw.js` `calolens-pwa-v14` cache trọn `10/10` depth maps).
  - **Kiểm thử:** `pytest` **`83 passed, 1 warning in 14.49s`**, `verify_live_v14.mjs` PASS (`0` JS error), `verify_cloudflare_preview.py` **`232/232` DOM IDs**, `ruff` **`All checks passed!`**, Graphify **`2,217 nodes / 4,674 edges / 145 communities`**. Chi tiết: [[Session-020-Privacy-Onboarding-Duplicate-v1.4]].
- **Xác minh thực tế ngày `2026-12-28` (CaloLens v1.3 — Signed Android APK & CH Play AAB Release):**
  - **Download APK & AAB thật (miễn phí):** `https://github.com/endenko/calolens-android-apk/releases/tag/v1.3.0` (`CaloLens-v1.3.apk` **`1.14 MB`**, `CaloLens-v1.3.aab` **`1.21 MB`**, build bằng PWABuilder CloudAPK / Bubblewrap; bản cục bộ ở `deploy/android/`).
  - **Live Vercel Production v1.3:** `https://calolens-v6.vercel.app` (`version: 1.3.0`, `schema: 0.7.0`, **`170 món / 16 nhóm`**, PNG icons `192/512/maskable`, `manifest.webmanifest` có 3 shortcuts, `/.well-known/assetlinks.json` gắn SHA-256 thật `F1:6F:CE:7C:...`, lọc Nhật ký theo buổi, giọng nói `vi-VN`, 4 preset mục tiêu nhanh, `sw.js` `calolens-pwa-v13`).
  - **Kiểm thử:** `verify_live_v13.mjs` PASS (`0` JS error), `verify_cloudflare_preview.py` **`221/221` DOM IDs**, `ruff` **`All checks passed!`**. Chi tiết: [[Session-019-Android-APK-AAB-v1.3]].
- **Xác minh thực tế ngày `2026-12-28` (CaloLens v1.2 — WHO Micronutrients, Print/PDF Report, Weekly Share, Water Reminder & Storage Integrity):**
  - **Live Vercel Production v1.2:** `https://calolens-v6.vercel.app` (`version: 1.2.0`, `schema: 0.7.0`, **`170 món / 16 nhóm`**, thêm ngưỡng vi chất WHO (`(Xn)`), báo cáo HTML/PDF in được, sao chép/chia sẻ thực đơn tuần, nhắc uống nước cục bộ, kiểm tra toàn vẹn/dọn trùng lặp `localStorage`, sửa tương phản Dark Mode cho Trợ lý dinh dưỡng, `sw.js` `calolens-pwa-v12`).
  - **Kiểm thử:** `verify_live_v12.mjs` PASS (WHO bars, report HTML `3,008` bytes, Dark Mode lime title `rgb(200, 242, 104)`, water reminder show + snooze, dedup `5 → 4`, `0` JS error), `verify_cloudflare_preview.py` **`218/218` DOM IDs**, `ruff` **`All checks passed!`**, Graphify **`2,135 nodes / 4,584 edges / 139 communities`**. Chi tiết: [[Session-018-Reports-Micros-Reminders-v1.2]].
- **Xác minh thực tế ngày `2026-12-28` (CaloLens v1.1 — Weight Trend Tracker & Deterministic Nutrition Assistant):**
  - **Live Vercel Production v1.1:** `https://calolens-v6.vercel.app` (`version: 1.1.0`, `schema: 0.7.0`, **`170 món / 16 nhóm`**, thêm **`⚖️ Cân nặng & Xu hướng`** + **`💡 Trợ lý dinh dưỡng (dữ liệu thật)`** trong tab `Thống kê`, `sw.js` `calolens-pwa-v11`).
  - **Kiểm thử:** `verify_live_v11.mjs` PASS (SVG polyline `3` điểm `-0.6 kg`, đường mục tiêu nét đứt, `5/5` Q&A nhanh + hỏi tự do `'bún đậu'` → `1 mẹt vừa (380 g) ≈ 638 kcal` sau khi sửa lặp `"1 1 "`, `0` JS error), `verify_cloudflare_preview.py` **`207/207` DOM IDs**, `ruff` **`All checks passed!`**, Graphify **`2,130 nodes / 4,579 edges / 135 communities`**. Chi tiết: [[Session-017-WeightTracker-Assistant-v1.1]].
- **Xác minh thực tế ngày `2026-12-28` (CaloLens v1.0 — Before/After & Bilingual Label OCR):**
  - **Live Vercel Production v1.0:** `https://calolens-v6.vercel.app` (`version: 1.0.0`, `schema: 0.7.0`, **`170 món / 16 nhóm`**, đủ 8 chế độ tương tác: `📷 Món ăn QC`, `🍜 10 ảnh mẫu`, `🤗 AI Lab (5 model)`, `🍽️ Trước/Sau`, `║▌ Mã vạch`, `🍳 Công thức`, `🔎 170 món`, `🧾 OCR / Nhãn`).
  - **Kiểm thử:** `verify_live_v10.mjs` PASS (OCR `1420 kJ → 339.4 kcal` & `Salt 3.8 g → 1494.9 mg Na`, Before/After `400 - (80-25) = 345 g` khớp Python `Decimal`, `0` JS error), `verify_cloudflare_preview.py` **`198/198` DOM IDs**, `ruff` **`All checks passed!`**. Chi tiết: [[Session-016-BeforeAfter-OCR-v10]].
- **Xác minh thực tế ngày `2026-12-28` (CaloLens v9 — Recipe Builder & Holdout 16 ảnh thật):**
  - **Live Vercel Production v9:** `https://calolens-v6.vercel.app` (`version: 0.9.0`, `schema: 0.7.0`, **`170 món / 16 nhóm`**, **`🍳 Công thức` Recipe Builder**, `20/20` WebP thật, Open Food Facts Barcode API, AI Lab KPI **`11/11`** + bảng holdout 6 ảnh mới & negative control phi thực phẩm).
  - **Kiểm thử:** `verify_live_v9.mjs` PASS (`1 srv=516.8` vs `2 srv=258.4`, `0` JS error), `verify_cloudflare_preview.py` **`182/182` DOM IDs**, `ruff` **`All checks passed!`**, `test_holdout_data_edges.py` **`22/22 PASSED`**. Chi tiết: [[Session-015-RecipeBuilder-Holdout-v9]].
- **Xác minh thực tế ngày `2026-12-28` (CaloLens v8 — 10 ảnh thật, 10 Depth V2 & Live Open Food Facts Barcode):**
  - **Live Vercel Production v8:** `https://calolens-v6.vercel.app` (`version: 0.8.0`, `schema: 0.7.0`, **`170 món / 16 nhóm`**, **`20/20` file `.webp` thật** = `10` ảnh món Việt + `10` bản đồ độ sâu Depth Anything V2, **Barcode API `GET /api/v1/barcode/:code`** qua Open Food Facts miễn phí).
  - **Kiểm thử:** `pytest` **`78 passed, 1 warning in 13.42s`**, `ruff` **`All checks passed!`**, live Edge CDP **`0` JS error**, đã xác minh live mã vạch **Hảo Hảo `8934563138165` (`454.5 kcal/100g`)** & **Gỏi cuốn `4 cuốn = ≈ 435 kcal`** (cả nước chấm). Chi tiết: [[Session-014-Barcode-10Photos-v8]].
- **Xác minh thực tế ngày `2026-12-28` (CaloLens v7 — 170 món, Piece-Count Clarification, Scoped DINO & 10-Photo Benchmark):**
  - **Live Vercel Production v7:** `https://calolens-v6.vercel.app` (`version: 0.7.0`, `schema: 0.7.0`, **`170 món / 16 nhóm`**, **bảng benchmark 10 ảnh thật**, `item_count` cho *Gỏi cuốn/Chả giò/Bánh khọt...*, `4` ảnh `.webp` thật + `4` bản đồ độ sâu `*_depth.webp`).
  - **Benchmark 10 ảnh thật (`ai/evaluation/batch_10_photos_benchmark.json`):** `VietTung04` đạt **`8/8 (100%)` in-taxonomy** (sai OOD `Cơm gà` → `Xôi xéo 93.3%` & `Trái cây` → `Bánh pía 24.2%`); `nateraw/food` đạt `2/10`; **scoped Grounding DINO (`ai/evaluation/dino_scoped_comparison.json`, `text_labels`, `threshold=0.38`)** xóa sạch `##th soup` & `baguette/fried egg` trên đĩa trái cây (`13→10` toàn `watermelon 66%`).
  - **Chi tiết phiên:** [[Session-013-Catalog-170-PieceCount-v7]].
- **Xác minh thực tế ngày `2026-12-28` (CaloLens v6 — Vercel Live + Depth Anything V2):**
  - **Live Vercel Production v6 (FREE HTTPS, Edge CDN phục vụ `.webp` thật):** `https://calolens-v6.vercel.app` (`version: 0.6.0`, `schema: 0.6.0`, **`150 món / 16 nhóm`**, **4 ảnh `.webp` món Việt thật + 4 bản đồ độ sâu `*_depth.webp` thật**, **5-Model AI Lab**, Serverless Node 24 API `POST /api/v1/images/qc` xác thực magic bytes).
  - **Mô hình thứ 5 từ Hugging Face (`ai/inference/depth_estimation_benchmark.py`, `ai/evaluation/depth_benchmark.json`):** **`depth-anything/Depth-Anything-V2-Small-hf`** (Apache-2.0, CPU load `11.47s`, `777–1,225 ms/ảnh`): tạo 4 bản đồ độ sâu tương đối (`6.5–15.6 KB` WebP), hợp nhất **Grounding DINO × Depth** (`elevation_vs_bg_p15`, công khai *không phải cm/g tuyệt đối*). UI có bộ chuyển **`◧ So sánh Depth | 🌈 Depth Map | 🎯 BBox DINO`** kèm split-slider kéo mượt.
  - **Kiểm thử đầu-cuối live Vercel + upload ảnh thật (Edge headless CDP):** **46/46 HTTP/API/binary assertions PASS** (`8/8` file `.webp` đúng `image/webp` & byte-for-byte `RIFF/WEBP`; `POST /api/v1/images/qc` pass JPEG thật, reject giả mạo magic bytes & `200×200`, cảnh báo ảnh tối/mờ). Tải thật `datasets/demo_samples/com_tam_suon_trung.jpg` (`796 KB`, `1152×864`) qua `<input type="file">` → `Server QC: ✓ ĐẠT CHUẨN`, **`0` console error, `0` failed HTTP request**.
  - **Checks:** `pytest` → **`67 passed, 1 warning in 12.44s`**; `ruff check` → **`All checks passed!`**; `scripts/verify_cloudflare_preview.py` → **`15/15` routes `200 OK`, `156/156` DOM IDs, `100%` parity**.
  - **Live Cloudflare Workers Preview v5 (FREE HTTPS):** `https://calolens-preview.endergaming134.workers.dev` (`version: 0.5.0`, `schema: 0.6.0`, **`150 món / 16 nhóm`**, **4-Model AI Lab**, `etag: 639b0f3d54bb555d5bc0143c383ac930d11b2a7094e8137c663b09f9d137ae66`, `GET /api/v1/ai/lab`, mesh gradient hero card, interactive **Grounding DINO BBox overlay**, `node --check` PASS)
  - **Multi-Model AI Benchmark thực đo (`ai/inference/multi_model_benchmark.py`, `ai/evaluation/multi_model_benchmark.json` — 4 dòng model Apache-2.0 khác họ):**
    1. `VietTung04/vit-l-16-food-classifier` (38 món Việt ViT-L-16, ~2.0s CPU): **3/3 (100%) in-taxonomy** (`Cơm tấm 99.7% → 740 kcal`, `Mì Quảng 99.5% → 500 kcal`, `Phở 64.3% → 440 kcal`), nhầm OOD `Cơm gà + Trà sữa` → `Xôi xéo (93.3%)`.
    2. `nateraw/food` (Food-101 ViT-Base, **~170 ms** CPU — nhanh ~11×): bắt `Phở` **85.2%**, thiên vị đồ Âu (`Mì Quảng` → `ramen 98.7%`, `Cơm tấm` → `steak 68.0%`).
    3. `IDEA-Research/grounding-dino-tiny` (Zero-Shot BBox Detector, ~6.1–9.7s CPU): bắt **`9–12 boxes/ảnh`**, tách đúng `milk tea cup` + `herbs` + `cucumber` + `sauce bowl` + `rice` trên `com_ga_tra_sua.jpg` và `shrimp`/`egg`/`peanuts`/`pork`/`noodles`/`rice cracker` trên `mi_quang.jpg` (công khai false positive trên ớt/muỗng sứ).
    4. `CreatorJarvis/FoodExtract-Vision-SmolVLM2-500M-fine-tune` (VLM 500M, ~18–23s CPU): trả dict `'...'`, **`food_items: []` rỗng cả 4 ảnh**, chấm sai `mi_quang.jpg` là `is_food: 0` → **loại khỏi production**.
  - **Hybrid Router (`backend/app/services/hybrid_router.py` + `backend/tests/test_hybrid_router.py`):** kết hợp ViT-VN + Food-101 + Grounding DINO, tự giữ độc lập đồ uống và bật cảnh báo xung đột OOD.
  - **Tự kiểm thử trực quan bằng Edge Headless Screenshots:** chụp & mở xem **10 ảnh thật** (`desktop_home`, `mobile_home`, `mobile_ailab`, `mobile_demo`, `mobile_diary`, `mobile_stats`, ...); đã phát hiện và sửa **5 lỗi thật** (`134→150` labels, `.stage` mobile padding, chồng nhãn Grounding DINO & nút `Ẩn BBox`, chồng ghim `Thịt heo`/`Đậu phộng` trên `Mì Quảng`, **pha loãng vi chất thiếu ngày** ở `Thống kê` → hiển thị rõ `(7n)` / `(4n)` / `(1n)`).
  - `backend/.venv/Scripts/pytest.exe backend/tests -q` → **67 passed, 1 warning in 10.94s**; `ruff check` → **All checks passed!**; `scripts/verify_cloudflare_preview.py` → **15/15 routes 200 OK, 149/149 DOM IDs, 100% Python↔JS parity**.
  - **Tích hợp Hugging Face chính thức (không rời rạc):** `backend/app/services/hf_provider.py` (`HuggingFaceLocalProvider` + `HuggingFaceInferenceProvider` sau `FoodRecognitionProvider`), `backend/app/data/hf_viet_label_map.json` (**38/38 = 100%** lớp món Việt của **`VietTung04/vit-l-16-food-classifier`**, Apache-2.0, fallback `nateraw/food`), `ai/inference/hf_food_classifier.py`, optional `[hf]` trong `backend/pyproject.toml`, cài `ai/.venv` (`torch 2.16.0+cpu`, `transformers 5.27.1`, `huggingface-hub 2.8.0`).
  - **Benchmark thực đo trên 4 ảnh mẫu (`ai/evaluation/hf_viet_food_benchmark.json`):** `com_tam_suon_trung.jpg` → **`Com tam` 99.7%** (`740.0 kcal`, **đã sửa lỗi `portion_estimator.py`** trước đó khớp nhầm `"cơm"` 180g → 333 kcal!), `mi_quang.jpg` → **`Mi quang` 99.5%** (`500.0 kcal`), `pho_bo.jpg` → **`Pho` 64.3%** vs `Bún bò Huế 34.8%` (`440.0 kcal`), `com_ga_tra_sua.jpg` → **ngoài 38 lớp (OOD)**, nhận nhầm `Xôi xéo` 93.3% & bỏ sót `Trà sữa` (minh chứng trung thực lý do cần Hybrid HF + VLM).
  - **Sửa lỗi đồng âm mới phát hiện:** `Cơm cháy` (`vn_com_chay_gion`) vs `Cơm chay` (`vn_com_chay`) — nâng exact diacritic match lên `120` / alias `112` trong `vietnamese_search.py` và Worker JS.
  - `backend/.venv/Scripts/pytest.exe backend/tests -q` → **64 passed, 1 warning in 11.37s**; `ruff check` → **All checks passed!**
  - **Nâng cấp v3 chi tiết:** Biểu đồ **Stacked Macro Bars** (`Đạm / Tinh bột / Chất béo`) + điều hướng ngày `< Hôm nay >` + sao chép từ hôm trước trong **Nhật ký**; tab **Thống kê `Tuần | Tháng | Năm`** + chuỗi ngày liên tiếp (**streak**) + **xuất CSV (UTF-8 BOM cho Excel)**; thước chia vạch (**ruler slider**) trong Bottom Sheet; **Sở thích & Cảnh báo dị ứng** (6 nhóm dị ứng/ăn kiêng); **Combo nhanh** (lưu & thêm 1 chạm); **kiểm tra Atwater trực tiếp** khi nhập nhãn; **gợi ý TDEE có preset `−300 / Duy trì / +250`**; **khôi phục JSON gộp chống trùng**; **Mẫu 7 ngày** tính deterministic từ catalog.
  - **Local Full v3 Bundle (`deploy/cloudflare/build_worker.py` + `scripts/verify_cloudflare_preview.py`):** Đã đồng bộ 1 nguồn sự thật đọc `vietnamese_foods_seed.json`, `assets/index.html` v3, **4 ảnh món Việt thật WebP** (`mi_quang.webp`, `com_tam_suon_trung.webp`, `pho_bo.webp`, `com_ga_tra_sua.webp`) với **viền phân vùng lime SVG phát sáng** + `clarification_engine.py` (`314 KB`, 15/15 routes 200 OK, **146/146 DOM IDs**, **100% parity** với Python `Decimal` calculator, `ruff` PASS). *(Bản live MCP hiện dùng `.svg` maps để tránh rủi ro lỗi base64 nhị phân; chạy `npx wrangler deploy` cục bộ để đẩy 4 ảnh `.webp` thật lên live.)*
  - `backend/.venv/Scripts/pytest.exe backend/tests -v` → **58 passed, 1 warning in ~9.5s** (lần xác minh `2026-12-27`)
  - `backend/.venv/Scripts/ruff.exe check backend/app backend/tests ai datasets` → **All checks passed!**
  - Expanded Vietnamese food catalog → **134 món ăn, hoa quả & thành phần / 16 nhóm mục 7.1** (`0.5.0-pending-review`, **24 hoa quả nhiệt đới**, **134/134 đạt kiểm định Atwater**, **0 trùng tên/alias/đồng âm**, endpoint `GET /api/v1/foods/categories`, đồng bộ seed idempotent)
  - Sửa lỗi nghiêm trọng trong `nutrition_matcher.py`: hoa quả/đồ uống/đóng gói không bị nhận nhầm là nguyên liệu món chính (tránh rơi tô **Hủ tiếu Nam Vang** khi chụp kèm trái cây!)
  - Bổ sung làm rõ **phần ăn được vs cả vỏ/hạt** (`edible_basis` cho trái cây nhiệt đới) và `sweetness_level` cho sinh tố/nước mía/chè; mở rộng **58 serving priors** trong `portion_estimator.py`
  - VLM pipeline upgrade & model audit (`scripts/audit_models_and_nutrition.py`, `GET /api/v1/models/status`) → **PASS** (đổi mặc định `gemini-2.0-flash` đã ngừng hoạt động → **`gemini-3.5-flash-lite`**, header `x-goog-api-key`, hỗ trợ `openai_compatible`, truyền đa góc `analyze_images()`, tiền xử lý ảnh trước VLM, chặn LLM bịa calo, bỏ giới hạn 100 món khi enrich)
  - Discrepancy & multi-dish demo (`scripts/run_food_demo.py`) trên 4 ảnh mẫu `datasets/demo_samples/` → **PASS** (đã sửa lỗi rơi `Trà sữa` `-416 kcal`, lỗi khớp nhầm sợi mì/nước dùng, và hiệu chỉnh hệ số nước dùng/đường trà sữa)
  - Web Admin Dashboard → mounted tại **`/admin`** (`apps/admin/`)
  - Pillow pixel QC + `preprocess_meal_image` + Daily Insights + Scan Stages + Admin/Audit API + AI benchmark harness & manifest validator → **PASS**
  - `ai/training/run_experiment.py` dry-run → **15 experiments (E0–E14), seeds `[0, 1, 2]`, `training_executed: false`**
  - Flutter structural audit (trong pytest) → **32 GoRouter routes, 0 broken relative imports, 0 empty `onPressed: () {}`, balanced braces, 0 leaked secret keys**
  - Graphify (`scripts/update_graph.ps1`) → **1,876 nodes, 3,972 edges, 124 communities** (`0` missing/dangling/collapsed edges, `2` self-loops)
  - RLS Static Audit → **28/28 bảng** trong `0001_initial_schema.sql` đều bật `ENABLE ROW LEVEL SECURITY` trong `0002_rls_policies.sql`.
  - Mobile Secret Audit → **0** khóa bí mật bị lộ trong `apps/mobile/lib/`.
  - AI Research Suite (`ai/`) → Đầy đủ metrics, anti-leakage meal-level splitter, hybrid fusion, `experiments.yaml` (E0–E14, chưa chạy huấn luyện GPU).
  - Flutter App (`apps/mobile/`) → **32/32 màn hình**, **18+ reusable components**, theme Light/Dark (`Be Vietnam Pro` + `Inter`), Drift/SQLite schema, Dio client, GoRouter.

## Hạn chế môi trường còn tồn tại (báo cáo trung thực)

- **Flutter / Dart SDK chưa cài:** Chưa chạy `flutter analyze`, `flutter test`, `build_runner`, hay build APK/AAB.
- **Supabase CLI chưa cài & Docker daemon chưa chạy:** Chưa chạy SQL migrations & `test_rls_dual_user.sql` trên PostgreSQL thật; backend đang xác minh bằng SQLite local store.
- **Không có API key thật (`GEMINI_API_KEY`, `OPENAI_API_KEY`, `USDA_FDC_API_KEY`):** Provider AI fail-closed trả `HTTP 503` thay vì bịa dữ liệu.
- **Không chạy huấn luyện GPU / không deploy dịch vụ trả phí:** Đúng theo quy tắc dự án.
- **`tree_sitter_sql` chưa cài trong Graphify:** 5 file `.sql` không nằm trong AST Graphify (nhưng đã được kiểm tra bằng pytest).

Xem chi tiết phiên tại [[Session-008-Deep-Catalog-134-And-Bugfixes]], [[Session-007-Catalog-112-Foods]], [[Session-006-Model-Audit-And-Pipeline-Upgrade]], [[Session-005-Food-Discrepancy-Test]], [[Session-004-Upgrades]], [[Session-002-Phases-02-to-12]] và việc tiếp theo tại [[Next-Actions]].
