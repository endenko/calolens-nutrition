---
title: Authentication API
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - api
  - auth
dependencies:
  - Backend-Architecture
related_files:
  - backend/app/api/v1/auth.py
verification_status: pending
---

# Authentication API

Xác thực qua Supabase Auth (JWT Bearer token). Endpoint bảo vệ bắt buộc kiểm tra chủ sở hữu tài nguyên.

| Method | Endpoint | Trạng thái | Phase |
| --- | --- | --- | --- |
| `GET` | `/api/v1/auth/me` | Stub `501` | [[Phase-03]] |

Luồng đăng nhập, Google/Apple Sign-In, quên mật khẩu, xác minh email và xóa tài khoản thực hiện qua `supabase_flutter` + đồng bộ bảng `profiles` ở backend.

Liên kết: [[Security-Policies]] · [[Mobile-Architecture]]
