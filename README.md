# CaloLens — AI Nutrition & Food Scanner

> **"Chụp món ăn, hiểu dinh dưỡng."**

CaloLens là ứng dụng di động theo dõi dinh dưỡng tích hợp AI, ưu tiên ẩm thực Việt Nam và có khả năng mở rộng sang món ăn quốc tế. Ứng dụng hỗ trợ nhận diện nhiều món ăn trong cùng một bức ảnh, ước lượng khẩu phần kèm khoảng sai số minh bạch, đặt câu hỏi làm rõ thông minh và lưu nhật ký dinh dưỡng cá nhân ngoại tuyến lẫn đồng bộ đám mây.

## Hai hướng phát triển song song

| Hướng | Mục tiêu | Công nghệ chính |
| --- | --- | --- |
| **Sản phẩm (MVP → Production)** | Ứng dụng thực tế cho người dùng Việt Nam | Flutter, FastAPI, Supabase, SQLite (Drift), VLM API, USDA FoodData Central |
| **Nghiên cứu khoa học** | *"A Multimodal Framework for Vietnamese Food Recognition and Calorie Estimation Using RGB Images, Instance Segmentation and Depth Information"* | YOLO Segmentation, Depth Estimation, Multimodal Fusion (`ai/` tách biệt khỏi `backend/`) |

## Cấu trúc thư mục

```text
CaloLens/
├── apps/
│   ├── mobile/          # Flutter + Dart (Riverpod, GoRouter, Dio, Drift/SQLite)
│   └── admin/           # Web Admin Dashboard (tùy chọn, placeholder)
├── backend/             # Python + FastAPI + Pydantic v2 + Decimal Nutrition Engine
├── ai/                  # Nghiên cứu CV/ML tách biệt (YOLO, VLM, Depth, OCR, E0–E14)
├── database/            # Supabase PostgreSQL migrations, seeds, RLS policies
├── datasets/            # Manifests, annotations, validation rules (không commit ảnh/raw)
├── docs/
│   └── CaloLens-Vault/  # Kho tri thức Obsidian-compatible (67 tài liệu + Mermaid + Mockups)
├── infrastructure/      # Docker, deployment, monitoring
├── scripts/             # Tiện ích phát triển (cập nhật Graphify, kiểm tra...)
├── .github/workflows/   # CI (Ruff, Pytest, Flutter Analyze/Test)
├── AGENTS.md            # Quy tắc bắt buộc cho AI Coding Agent
├── docker-compose.yml   # Môi trường phát triển local
└── .env.example         # Mẫu biến môi trường (không chứa bí mật thật)
```

## Toolchain phát triển & trạng thái môi trường

Trạng thái kiểm tra thực tế (2026-12-27, Windows 11 / PowerShell 5.1):

| Công cụ | Trạng thái | Ghi chú |
| --- | --- | --- |
| Git | Đã cài (`2.55.0.windows.5`) | Đã khởi tạo nhánh `main` |
| Python / `uv` | Đã cài (`3.11.0` / `0.12.11`) | Backend dùng `backend/.venv` cô lập |
| Node.js | Đã cài (`v24.19.0`) | Sẵn sàng cho tooling phụ trợ |
| Docker CLI | Đã cài (`29.7.2`) | Docker Desktop daemon chưa chạy |
| Serena MCP | Đã kết nối (`serena-agent 2.1.0`) | Quản lý symbol & project memories |
| Graphify | Đã cài (`graphifyy 0.9.130`) | AST graph không cần API key |
| Obsidian Desktop | Chưa cài | Vault Markdown đọc tốt không cần Obsidian |
| Flutter / Dart | Chưa cài | Đã scaffold `apps/mobile/`, cần cài SDK để chạy build/test |
| Supabase CLI | Chưa cài | Sẽ cần ở Phase 03 cho local migrations/RLS |

Chi tiết hướng dẫn cài đặt từng công cụ xem tại [Environment-Setup.md](docs/CaloLens-Vault/11-Deployment/Environment-Setup.md).

## Quick Start (Backend)

```powershell
# 1. Tạo môi trường ảo và cài dependencies
uv venv backend/.venv --python 3.11
uv pip install --python backend/.venv/Scripts/python.exe -r backend/requirements.txt

# 2. Chạy kiểm thử & lint
backend/.venv/Scripts/pytest.exe backend/tests -v
backend/.venv/Scripts/ruff.exe check backend/app backend/tests ai/inference

# 3. Khởi động API server local
backend/.venv/Scripts/uvicorn.exe app.main:app --app-dir backend --reload --port 8000
```

## Tài liệu quan trọng

- Quy tắc AI Agent: [AGENTS.md](AGENTS.md)
- Trang chủ Knowledge Vault: [Project-Overview.md](docs/CaloLens-Vault/00-Home/Project-Overview.md)
- Tiến độ hiện tại: [Current-Progress.md](docs/CaloLens-Vault/00-Home/Current-Progress.md)
- Việc tiếp theo: [Next-Actions.md](docs/CaloLens-Vault/00-Home/Next-Actions.md)
- Bản đồ kiến trúc: [System-Architecture.md](docs/CaloLens-Vault/02-Architecture/System-Architecture.md)
