---
title: Session 019 — CaloLens v1.3 (Android Signed APK + CH Play AAB + Digital Asset Links + Voice & Goal Presets)
status: completed
phase: phase-12
created: 2026-12-28
updated: 2026-12-28
tags:
  - session-log
  - android
  - apk
  - aab
  - ch-play
  - twa
  - vercel
dependencies:
  - Current-Progress
  - Session-018-Reports-Micros-Reminders-v1.2
related_files:
  - scripts/generate_app_icons.py
  - deploy/cloudflare/assets/index.html
  - deploy/vercel/build_vercel.py
  - deploy/android/README.md
  - .github/workflows/build_flutter_apk.yml
  - graphify-out/graph.json
verification_status: verified
---

# Session 019 — CaloLens v1.3 & Android APK / AAB

## Tính năng mới trong CaloLens v1.3
1. **Chuẩn Android TWA / CH Play Manifest:**
   - Sinh 3 PNG icons chuẩn launcher bằng Pillow (`scripts/generate_app_icons.py`): `icon-192.png` (`9,316 B`), `icon-512.png` (`24,368 B`), `icon-512-maskable.png` (`12,445 B`, safe-zone adaptive icon).
   - Nâng cấp `manifest.webmanifest` với `id`, `scope`, `display_override`, `categories`, 4 icons (PNG + SVG), và 3 Android long-press `shortcuts` (`/?tab=scan`, `/?tab=stats`, `/?tab=diary` hỗ trợ deep-link trực tiếp trong `boot()`).
   - Bổ sung `/.well-known/assetlinks.json` đã gắn đúng **SHA-256 fingerprint thật** của keystore ký APK: `F1:6F:CE:7C:F0:2D:80:0D:62:1E:14:8B:ED:3D:4E:2F:1A:BC:20:B4:23:2B:24:B2:66:AA:B4:D3:17:43:3A:A9`.
2. **Tính năng UI mới:**
   - Bộ lọc buổi ăn trong **Nhật ký** (`Tất cả | Sáng | Trưa | Tối | Phụ`).
   - Nhập **giọng nói tiếng Việt (`Web Speech API vi-VN`)** ở ô Tìm 170 món và Trợ lý dinh dưỡng (fallback thông báo trung thực nếu trình duyệt không hỗ trợ).
   - **4 Preset mục tiêu nhanh** (`Giữ cân`, `Nhẹ nhàng`, `Giàu đạm`, `Ưu tiên xơ`) trong tab `Cá nhân`.
   - Sửa tương phản Dark Mode cho tiêu đề card `🧾 Đọc nhãn dinh dưỡng (OCR tiếng Việt / Anh)`.
   - Card **📲 Tải Android APK & Google Play** + hướng dẫn **Lộ trình CH Play** trong tab `Cá nhân`.
3. **Workflow APK Flutter thuần:** `.github/workflows/build_flutter_apk.yml` (sẵn sàng khi nối Supabase/Flutter).

## Build & Phát hành Android APK + AAB THẬT
- **Công cụ build:** Dịch vụ chính thức **PWABuilder CloudAPK** (Google Bubblewrap), hoàn tất trong `47.3s`.
- **Kiểm tra nhị phân thật:**
  - `CaloLens-v1.3.apk`: **`1,198,126 bytes`** (`1.14 MB`, `426` entries, `AndroidManifest.xml: True`, `classes.dex: True`, đã ký `META-INF/CALOLENS.SF` & `META-INF/CALOLENS.RSA`).
  - `CaloLens-v1.3.aab`: **`1,271,612 bytes`** (`1.21 MB`, `431` entries, `BundleConfig.pb: True`, chuẩn Google Play Console / CH Play).
- **Link tải trực tiếp miễn phí (GitHub Releases public):** `https://github.com/endenko/calolens-android-apk/releases/tag/v1.3.0`
- **Bản lưu cục bộ:** `deploy/android/CaloLens-v1.3.apk` và `deploy/android/CaloLens-v1.3.aab`.
- **Bảo mật:** `signing.keystore` và file mật khẩu được giữ cục bộ trong thư mục scratch (tuyệt đối không commit hay upload).

## Kiểm thử
- **Live Vercel v1.3 E2E (`verify_live_v13.mjs`):** `/health v1.3.0`, `170` foods, `manifest.webmanifest` (4 icons, 3 shortcuts), cả 3 PNG icon hợp lệ magic bytes, `assetlinks.json`, deep-link `/?tab=diary`, lọc bữa sáng OK, preset `muscle` (`2300 kcal`, `155g P`), link tải APK OK, **`0` JS runtime errors**. Đã kiểm tra ảnh `v13_diary_filter.png`, `v13_profile_apk_presets.png`, `icon-192.png`.
- **`verify_cloudflare_preview.py`:** `221/221` DOM IDs (`0` missing), `15/15` routes `200 OK`, `100%` parity.
- **`ruff check`:** `All checks passed!`.

## Hạn chế trung thực (CH Play)
- **Không thể tự đăng trực tiếp lên CH Play** vì Google Play Console yêu cầu **tài khoản nhà phát triển trả phí ($25 USD/lần)** + xác minh danh tính của bạn + closed testing tối thiểu 12 người × 14 ngày (tài khoản cá nhân mới).
- File `.aab` chuẩn đã sẵn sàng để bạn upload khi có tài khoản Google Play Console.
- Chưa nối Supabase cloud hoặc `GEMINI_API_KEY` trên production.
