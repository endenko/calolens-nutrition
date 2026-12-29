---
title: Session 021 — CaloLens v1.5 (Google Play Store Asset Package, Undo Delete, Deep Links, Dark Mode Audit & 47-Point Self-Test)
status: completed
phase: phase-12
created: 2026-12-29
updated: 2026-12-29
tags:
  - session-log
  - ch-play
  - play-store-assets
  - full-audit
  - dark-mode
  - vercel
dependencies:
  - Current-Progress
  - Session-020-Privacy-Onboarding-Duplicate-v1.4
related_files:
  - scripts/generate_feature_graphic.py
  - deploy/android/play_store_assets/PLAY_STORE_LISTING.md
  - deploy/android/play_store_assets/feature-graphic-1024x500.png
  - deploy/cloudflare/assets/index.html
  - deploy/vercel/build_vercel.py
  - graphify-out/graph.json
verification_status: verified
---

# Session 021 — CaloLens v1.5 & Hồ sơ CH Play đầy đủ

## Nâng cấp & Hoàn thiện gói CH Play
1. **Bộ tài nguyên Google Play Console (`deploy/android/play_store_assets/`):**
   - `feature-graphic-1024x500.png` (`167,663 B`, sinh bằng Pillow `scripts/generate_feature_graphic.py`, dùng ảnh *Cơm tấm* WebP thật + badge `~740 kcal` + `Phi y tế`).
   - **6 ảnh chụp màn hình điện thoại (`780×1688` PNG, chuẩn 9:19.5):** `01_home_dashboard.png` → `06_dark_assistant_weight.png`.
   - `PLAY_STORE_LISTING.md` (tên app 25/30 ký tự, mô tả ngắn 75/80 ký tự, mô tả đầy đủ VI, Release Notes, bảng khai báo **Data Safety** khớp `/privacy`, checklist 6 bước nộp Closed Testing).
2. **Nâng cấp sản phẩm v1.5 (`https://calolens-v6.vercel.app`):**
   - **Hoàn tác xóa món (`Hoàn tác` 5 giây)** thay cho xóa mất ngay trong Bottom Sheet chỉnh sửa.
   - **Deep-link `/?tab=scan&mode=<mode>`** + phím tắt Android thứ 4 **`Quét mã vạch`** (`/?tab=scan&mode=barcode`).
   - **SEO / Chia sẻ mạng xã hội:** `og:image`, `og:title`, `og:description`, `twitter:card` trỏ tới `/feature-graphic.png`, cùng `/robots.txt` và `/sitemap.xml`.
3. **Sửa 2 lỗi trực quan thật phát hiện qua tự kiểm thử 6 ảnh mobile:**
   - **7 vị trí tương phản Dark Mode** (`st-recorded`, `st-streak`, `clarifyHtml`, AI Lab summary, Recipe & Before/After result headings) → đổi sang `.assistant-title` (`#174936` sáng / `#C8F268` tối).
   - **Chồng nhãn `Mỡ hành · 10g` & `Cơm · 180g`** trên ảnh `Cơm tấm` → tách tọa độ pin rõ ràng (`[27, 30]` vs `[30, 50]`).

## Kết quả tự kiểm thử toàn diện
- **`verify_full_v15.mjs`:** **`47/47` PASS** (gồm `/health v1.5.0`, `/ready`, `manifest.webmanifest`, `assetlinks.json`, `/privacy`, `/robots.txt`, `/sitemap.xml`, `/sw.js`, `4` PNG icons/banner, **20/20** WebP ảnh & depth maps, `16` nhóm, đồng âm `bò`/`bơ`, sầu riêng `whole→edible 96g` giữ `null`, Gỏi cuốn `4 cuốn = 320g / 400 kcal`, Barcode GS1 invalid `400` + Hảo Hảo live `200`, Before/After `345g`, OCR VI comma/kJ/salt/`null`, Image QC chặn magic bytes giả, deep-link Barcode, **`0` tràn ngang trên `390×844`**, xóa & hoàn tác `4→3→4`, **`0` JS runtime errors**, **`0` failed HTTP requests**).
- **`verify_cloudflare_preview.py`:** `233/233` DOM IDs (`0` missing), `15/15` routes `200 OK`, `100%` parity.
- **`ruff check`:** `All checks passed!`.

## Trung thực về APK/AAB & CH Play
- Gói **`CaloLens-v1.3.apk` (`1.14 MB`) & `CaloLens-v1.3.aab` (`1.21 MB`)** đã ký hợp lệ bằng `signing.keystore` (SHA-256 `F1:6F:CE:7C:...` khớp live `/.well-known/assetlinks.json`) đang sẵn trên [GitHub Releases](https://github.com/endenko/calolens-android-apk/releases/tag/v1.3.0) và tự động mở giao diện **v1.5.0** mới nhất qua TWA.
- Thử tái biên dịch `versionCode=15` qua PWABuilder `signingMode: "mine"` bị lỗi nội bộ `500` từ phía server PWABuilder nên giữ nguyên bản APK/AAB đã ký & đã xác thực ở `v1.3.0` (không làm lệch SHA-256).
- Xuất bản trực tiếp lên CH Play cần tài khoản **Google Play Console ($25 USD/lần)** + xác minh danh tính + **12 tester × 14 ngày** closed testing của bạn.
