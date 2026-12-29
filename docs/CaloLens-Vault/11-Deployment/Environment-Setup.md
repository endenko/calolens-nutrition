---
title: Environment Setup & Verified Tool Audit
status: active
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - deployment
  - environment
dependencies: []
related_files:
  - README.md
  - .env.example
verification_status: verified
---

# Environment Setup & Verified Tool Audit

Kết quả kiểm tra trực tiếp ngày `2026-12-27` trên Windows 11 (PowerShell 5.1):

| Công cụ | Trạng thái | Phiên bản / Đường dẫn |
| --- | --- | --- |
| Git | Đã cài | `git 2.55.0.windows.5` |
| Python | Đã cài | `Python 3.11.0` (`AppData\Local\Programs\Python\Python311\python.exe`) |
| `uv` | Đã cài | `uv 0.12.11` |
| Node.js | Đã cài | `v24.19.0` |
| Docker CLI | Đã cài (daemon tắt) | `Docker version 29.7.2` (cần mở Docker Desktop nếu chạy container) |
| Serena MCP | Đã kết nối | `serena-agent v2.1.0` |
| Graphify | Đã cài | `graphifyy v0.9.130` (`C:\Users\Admin\.local\bin\graphify.exe`) |
| Flutter / Dart | **Chưa cài** | Cần cài để chạy/build `apps/mobile/` |
| Supabase CLI | **Chưa cài** | Cần cài ở [[Phase-03]] |
| Obsidian Desktop | **Chưa cài** | Tùy chọn; Vault đọc tốt dưới dạng Markdown thuần |

## Hướng dẫn cài đặt các công cụ còn thiếu (Windows)

### 1. Flutter SDK (cần cho Phase 02+)
1. Tải Flutter Windows stable zip từ trang chủ Flutter và giải nén vào `C:\src\flutter`.
2. Thêm `C:\src\flutter\bin` vào biến môi trường `PATH`.
3. Kiểm tra bằng: `flutter doctor`.

### 2. Supabase CLI (cần cho Phase 03+)
```powershell
scoop bucket add supabase https://github.com/supabase/scoop-bucket.git
scoop install supabase
# hoặc dùng npx: npx supabase --version
```

### 3. Docker Desktop (tùy chọn cho container local)
Mở Docker Desktop để kích hoạt daemon `dockerDesktopLinuxEngine`, sau đó chạy `docker info`.

### 4. Obsidian Desktop (tùy chọn)
Tải Obsidian và chọn **Open folder as vault** → `docs/CaloLens-Vault/`.

Liên kết: [[Deployment-Guide]] · [[Phase-01]]
