---
title: Release Checklist
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - deployment
  - release
dependencies:
  - Test-Plan
  - Security-Policies
related_files:
  - .github/workflows/ci.yml
verification_status: pending
---

# Release Checklist (Phase 12)

- [ ] Toàn bộ unit tests & integration tests `PASS` trên CI.
- [ ] `ruff check` không có lỗi; `flutter analyze` không có lỗi.
- [ ] Dual-user RLS isolation tests (`user_a` vs `user_b`) `PASS`.
- [ ] Kiểm tra không có bí mật / `SERVICE_ROLE_KEY` / AI key trong Flutter build hoặc Git history.
- [ ] Private storage buckets + temporary signed URLs được xác minh.
- [ ] Chức năng xuất dữ liệu & xóa tài khoản hoạt động đúng.
- [ ] Đã kiểm chứng AI trên tập ảnh món Việt thực tế và ghi rõ giới hạn sai số trong UI.
- [ ] Build Android APK/AAB (và iOS khi môi trường hỗ trợ) đã smoke test.
- [ ] Tài liệu Obsidian Vault và Graphify graph đã cập nhật khớp mã nguồn.

Liên kết: [[Phase-12]] · [[Deployment-Guide]] · [[Monitoring]]
