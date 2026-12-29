---
title: Session 022 — CaloLens v1.6 (APK Size Breakdown Audit, Live In-App Camera, Offline Fallback Engine, 1-Day Allergy-Safe Meal Planner)
status: completed
phase: phase-12
created: 2026-12-29
updated: 2026-12-29
tags:
  - session-log
  - offline-first
  - live-camera
  - meal-planner
  - apk-audit
  - vercel
dependencies:
  - Current-Progress
  - Session-021-CHPlay-Package-FullAudit-v1.5
related_files:
  - deploy/cloudflare/assets/index.html
  - deploy/vercel/build_vercel.py
  - scripts/audit_repo_and_ai_footprint.py
  - graphify-out/graph.json
verification_status: verified
---

# Session 022 — CaloLens v1.6

## Giải thích trung thực: Vì sao APK chỉ `1.14 MB`?
- **`deploy/android/CaloLens-v1.3.apk` (`1,198,126 B` ≈ `1.14 MB`)** là **Trusted Web Activity (TWA)** thin launcher:
  - `res/` (`450,147 B`), `resources.arsc` (`341,980 B`), `classes.dex` (`298,376 B`), `META-INF/` (`38,793 B`), `kotlin/` (`11,134 B`), `AndroidManifest.xml` (`3,179 B`), `assets/dexopt/` (`1,055 B`).
  - **Không nhúng** HTML/WebP/DB/Flutter engine/AI weights bên trong APK; toàn bộ web/API thật (`1,226,489 B`, `42` files) tải từ `https://calolens-v6.vercel.app` và cache bởi Service Worker.
- **Native Flutter (`apps/mobile/lib/`):** `62` file Dart (`3,884` dòng) — khi biên dịch bằng Flutter SDK sẽ khoảng `~25–60 MB` (hoặc `~150–400+ MB` nếu nhúng trực tiếp model AI như ViT-L-16 / Depth V2).

## Nâng cấp chính trong v1.6
1. **Live In-App Camera Stream (`getUserMedia`):** bật/tắt camera trực tiếp trong khung ngắm (`#cam-live-btn`), đổi camera trước/sau (`#cam-flip-btn`), chụp ảnh thẳng từ `<video>` vào Canvas/Server QC, tự giải phóng tracks khi rời tab/mode.
2. **Offline-First Deterministic Fallback Engine (`calcOfflineItem` + `searchFoodsOffline`):** tính calo/macro (khớp `_roundHalfUp` Python, giữ `null`, hỗ trợ `whole→edible`) và tìm 170 món ngay trên thiết bị khi mất mạng; thêm banner trạng thái `#offline-bar` theo sự kiện `online`/`offline`.
3. **SW Pre-cache toàn bộ 6 JSON API cốt lõi (`calolens-pwa-v16`):** pre-cache `/api/v1/foods/categories`, `/api/v1/foods?page=1&page_size=100`, `page=2`, `/api/v1/sample-scans`, `/api/v1/models/status`, `/api/v1/ai/lab`, `10` ảnh WebP, `10` depth maps, `/privacy` và icons.
4. **Gợi ý thực đơn 1 ngày lọc dị ứng (`day_plan`):** trong Trợ lý dinh dưỡng, chọn 4 bữa (Sáng/Trưa/Tối/Phụ) từ 170 món thật khớp mục tiêu calo và loại bỏ món trùng `state.prefs` dị ứng, kèm nút **`Nạp vào hôm nay`** 1 chạm.
5. **Sửa triệt để lặp nhãn `"1 1 mẹt vừa"`** còn sót ở nhánh câu hỏi tự do trong Trợ lý dinh dưỡng.
6. **Script kiểm toán dung lượng thực:** `scripts/audit_repo_and_ai_footprint.py`.

## Kiểm thử
- **Live Vercel v1.6 E2E (`verify_live_v16.mjs`):** `/health v1.6.0`, `sw.js v16` pre-cache APIs, offline fallback durian `96 g` / `sodium_mg: null` & `bún đậu` → `vn_bun_dau_mam_tom`, trợ lý `"1 mẹt vừa (380 g) ≈ 638 kcal"`, `day_plan` lọc `seafood` sinh `4` bữa & nạp vào hôm nay OK, live camera controls OK, **`0` JS runtime errors**. Đã kiểm tra ảnh `v16_dayplan_allergy_safe.png` & `v16_camera_live_ui.png`.
- **`verify_cloudflare_preview.py`:** `241/241` DOM IDs (`0` missing), `15/15` routes `200 OK`, `100%` parity.
- **`ruff check`:** `All checks passed!`.
- **Graphify:** `2,243` nodes, `4,703` edges, `134` communities.
