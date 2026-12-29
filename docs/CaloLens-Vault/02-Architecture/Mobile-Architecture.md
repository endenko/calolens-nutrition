---
title: Mobile Architecture
status: approved
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - architecture
  - mobile
  - flutter
dependencies:
  - System-Architecture
related_files:
  - apps/mobile/pubspec.yaml
  - apps/mobile/lib/main.dart
  - apps/mobile/lib/core/config/app_config.dart
verification_status: reviewed
---

# Mobile Architecture (Flutter)

## Ngăn xếp công nghệ

- **Framework:** Flutter + Dart (`>=3.4.0 <4.0.0`)
- **State Management:** Riverpod (`flutter_riverpod`)
- **Navigation:** GoRouter (`go_router`)
- **Networking:** Dio (`dio`) kèm interceptor đính kèm `Authorization` token & `X-Request-ID`
- **Local Persistence:** Drift + SQLite (`drift`, `sqlite3_flutter_libs`)
- **Camera & Media:** `camera`, `image_picker`
- **Charts:** `fl_chart`
- **Auth:** `supabase_flutter` (chỉ nhận `MOBILE_SUPABASE_URL` và `MOBILE_SUPABASE_ANON_KEY`)

## Phân tầng Feature-First

```text
apps/mobile/lib/
├── core/        # config, constants, network, storage, theme, errors, utilities
├── features/    # 16 module tính năng độc lập (camera, food_scanner, meal_diary...)
└── shared/      # widgets (18 reusable components), models, services
```

## Chiến lược Offline Sync (Guest ↔ Cloud)

1. Mỗi bản ghi cục bộ (`meals`, `meal_items`, `water_logs`, `favorite_foods`) có UUID `id` sinh phía client và `sync_status` (`local_only`, `pending_upload`, `synced`, `conflict`).
2. Khi người dùng ở Guest Mode đăng ký tài khoản, ứng dụng chạy migration một chiều idempotent theo UUID (`ON CONFLICT DO NOTHING` / kiểm tra trùng) sau khi người dùng xác nhận.
3. Thay đổi khi mất mạng vào hàng đợi `sync_queue` và thử lại theo exponential backoff khi kết nối trở lại.
4. **Quy tắc bảo mật:** Tuyệt đối không đưa `SUPABASE_SERVICE_ROLE_KEY`, `GEMINI_API_KEY`, `OPENAI_API_KEY`, hoặc `USDA_FDC_API_KEY` vào mã nguồn mobile.

Liên kết: [[Design-System]] · [[Screen-Inventory]] · [[Components]] · [[Phase-02]]
