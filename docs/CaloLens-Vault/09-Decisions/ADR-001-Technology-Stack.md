---
title: ADR-001 — Technology Stack
status: accepted
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - adr
  - architecture
dependencies:
  - System-Architecture
related_files:
  - apps/mobile/pubspec.yaml
  - backend/pyproject.toml
verification_status: reviewed
---

# ADR-001: Technology Stack Selection

- **Trạng thái:** Accepted
- **Bối cảnh:** Cần ứng dụng mobile đa nền tảng mượt mà, offline-first, backend AI Python linh hoạt và hệ sinh thái phát triển có cấu trúc tri thức bền vững.
- **Quyết định:**
  - Mobile: **Flutter + Dart** (Riverpod, GoRouter, Dio, Drift/SQLite, FL Chart).
  - Backend: **Python 3.11 + FastAPI + Pydantic v2** (dùng `uv` quản lý môi trường).
  - Cloud Data/Auth/Storage: **Supabase** (PostgreSQL + RLS, Auth, Private Storage).
  - AI Research: **PyTorch + OpenCV + ONNX Runtime** tách riêng trong `ai/`.
  - Dev Toolchain: **Serena MCP + Graphify + Obsidian-compatible Markdown Vault**.
- **Hệ quả:** Một codebase mobile cho Android/iOS, tách biệt tốt nghiên cứu ML với sản phẩm; cần cài Flutter SDK & Supabase CLI trên máy phát triển hiện tại.

Liên kết: [[System-Architecture]] · [[Environment-Setup]]
