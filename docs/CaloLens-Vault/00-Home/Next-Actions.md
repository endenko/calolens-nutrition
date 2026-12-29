---
title: Next Actions
status: active
phase: phase-12
created: 2026-12-27
updated: 2026-12-27
tags:
  - home
  - next-actions
dependencies:
  - Current-Progress
related_files:
  - docs/CaloLens-Vault/11-Deployment/Environment-Setup.md
  - docs/CaloLens-Vault/11-Deployment/Release-Checklist.md
verification_status: reviewed
---

# Next Actions

1. **Cài Flutter SDK** (theo [[Environment-Setup]]) rồi chạy:
   ```powershell
   cd apps/mobile; flutter pub get; dart run build_runner build; flutter analyze; flutter test
   ```
2. **Thiết lập Supabase project / Supabase CLI** và áp dụng các file trong `database/migrations/`, `database/policies/`, `database/functions/`, `database/seeds/`, sau đó chạy `database/tests/test_rls_dual_user.sql`.
3. **Điền API keys phía backend** trong `.env` (tuyệt đối không đưa vào Flutter) để bật nhận diện VLM thật (`GEMINI_API_KEY` / `OPENAI_API_KEY`) và `USDA_FDC_API_KEY`.
4. **Chuẩn bị dataset món ăn Việt Nam thực tế** có cân bếp đo khối lượng ground truth để đánh giá E0–E14 và cập nhật [[Experiment-Results]].
5. **Hoàn thiện kiểm duyệt bảng thành phần dinh dưỡng Việt Nam chính thức** để nâng các bản ghi seed từ `pending_review` lên `verified`.
6. **Commit Git** khi bạn sẵn sàng lưu lại toàn bộ Phases 01–12.

Liên kết: [[Release-Checklist]] · [[Environment-Setup]] · [[Development-Dashboard]]
