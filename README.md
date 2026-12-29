# CaloLens — AI Nutrition & Food Scanner (v2.6.0)

> **"Chụp món ăn, hiểu dinh dưỡng."**

CaloLens là ứng dụng theo dõi dinh dưỡng tích hợp AI, ưu tiên ẩm thực Việt Nam (**170 món ăn / 16 nhóm**) và có thể mở rộng sang món ăn quốc tế. Ứng dụng hỗ trợ nhận diện món ăn **trực tiếp trên thiết bị (ONNX Food-101 `q4` ~57.6 MB)**, quét mã vạch đa nền tảng (Open Food Facts + ZXing fallback), đọc nhãn OCR (kJ→kcal, muối→natri), ước lượng Before/After, xây công thức nấu ăn, tính toán calo **tất định bằng `Decimal`**, đặt câu hỏi làm rõ thông minh và hoạt động **offline-first**.

## Trải nghiệm trực tiếp & Bản phát hành

| Kênh | Địa chỉ |
| --- | --- |
| **Web App / PWA (Live HTTPS)** | https://calolens-v6.vercel.app (`v2.6.0`, network-first SW `calolens-pwa-v26`) |
| **Android TWA APK / AAB** | https://github.com/endenko/calolens-android-apk/releases/tag/v1.3.0 (`CaloLens-v1.3.apk`, tự tải UI mới `v2.6.0`) |
| **Chính sách quyền riêng tư** | https://calolens-v6.vercel.app/privacy |

## Benchmark thực tế (ONNX `q4` trên trình duyệt mobile, không bịa số liệu)

| Ảnh thử nghiệm (`400×300` WebP) | Chế độ | Thời gian | Top-1 dự đoán (`swin-finetuned-food101-ONNX q4`) |
| --- | --- | --- | --- |
| `pho_bo.webp` | Cold start (tải model 57.6 MB + chạy) | `12.0s–14.6s` | `pho` (`86.2%` → **Phở bò**) |
| `com_tam_suon_trung.webp` | Warm cached | `3.0s` (`2,046 ms`) | `pork_chop` (`47.2%` → **Sườn nướng**) |
| `com_ga_tra_sua.webp` | Warm cached | `2.1s` (`1,553 ms`) | `grilled_salmon` (`36.0%` — giới hạn Food-101 với món Việt) |

> **Lưu ý trung thực:** Model on-device Food-101 chỉ gồm 101 lớp món quốc tế. Với món Việt nhiều thành phần (cơm gà, bún đậu, mì Quảng...), luôn xác nhận/chỉnh sửa từ **170 món** trước khi lưu, hoặc cấu hình biến môi trường `GEMINI_API_KEY` trên Vercel để bật hook đa phương thức `POST /api/v1/images/analyze` (`gemini-3.5-flash-lite`).

## Hai hướng phát triển song song

| Hướng | Mục tiêu | Công nghệ chính |
| --- | --- | --- |
| **Sản phẩm (MVP → Production)** | Ứng dụng thực tế cho người dùng Việt Nam | FastAPI, Vercel Node 24 Serverless API, Flutter (`apps/mobile/`), Supabase SQL migrations, Transformers.js ONNX `q4`, ZXing, Tesseract.js |
| **Nghiên cứu khoa học** | Nhận diện & ước lượng dinh dưỡng đa phương thức món Việt | YOLO Segmentation, Grounding DINO, Depth Anything V2 (10 depth maps), ViT-VN, Food-101 (`ai/` tách biệt khỏi `backend/`) |

## Cấu trúc thư mục

```text
calolens-nutrition/
├── apps/
│   ├── mobile/          # Flutter + Dart (65 file, bundle offline 170 món + 10 ảnh WebP)
│   └── admin/           # Web Admin Dashboard (tùy chọn)
├── backend/             # Python + FastAPI + Pydantic v2 + Decimal Nutrition Engine (100 pytest)
├── ai/                  # Nghiên cứu CV/ML tách biệt & JSON benchmark thật
├── database/            # Supabase PostgreSQL migrations, seeds, RLS policies
├── datasets/            # Demo/holdout samples & validation scripts
├── deploy/
│   ├── cloudflare/      # Giao diện mobile PWA chính (assets/index.html + 10 WebP + 10 Depth)
│   └── vercel/          # Builder single-source-of-truth (build_vercel.py → calolens-v6.vercel.app)
├── docs/CaloLens-Vault/ # Kho tri thức Obsidian (tới Session-027, YAML frontmatter + WikiLinks)
├── graphify-out/        # Knowledge graph (AST + multigraph diagnostics)
├── .serena/memories/    # Project memories cho Serena MCP
├── scripts/             # Kiểm thử parity, audits, update_graph.ps1
└── AGENTS.md            # Quy tắc kiến trúc & 3-tool workflow bắt buộc
```

## Quy tắc kiến trúc bất biến

- **Tính toán tất định:** Mọi phép tính calo/macro chạy qua `Decimal` (`backend/app/services/nutrition_calculator.py`), không để LLM tự bịa con số.
- **Giữ nguyên giá trị thiếu:** Chất dinh dưỡng thiếu luôn là `None` / `null`, không ép về `0`.
- **Không bịa kết quả AI / sai số:** Không tạo % tiến độ giả; mọi khẩu phần đều ghi nhãn ước tính kèm khoảng `[min, max]`.
- **Tách biệt & bảo mật:** Không commit `.env`, API key, keystore, `.apk`/`.aab`, hay ảnh người dùng cá nhân.

## Quick Start (Backend & Verification)

```powershell
# 1. Tạo môi trường ảo và cài dependencies
uv venv backend/.venv --python 3.11
uv pip install --python backend/.venv/Scripts/python.exe -r backend/requirements.txt

# 2. Lint & Pytest
$env:PYTHONPATH="."
backend/.venv/Scripts/ruff.exe check backend/app backend/tests ai/inference
backend/.venv/Scripts/pytest.exe backend/tests -q

# 3. Build bundle Vercel & kiểm tra parity DOM / API / toán học
backend/.venv/Scripts/python.exe deploy/vercel/build_vercel.py
backend/.venv/Scripts/python.exe scripts/verify_cloudflare_preview.py

# 4. Cập nhật đồ thị tri thức Graphify
powershell -ExecutionPolicy Bypass -File scripts/update_graph.ps1
```

## Tài liệu quan trọng

- Quy tắc AI Agent: [AGENTS.md](AGENTS.md)
- Trang chủ Knowledge Vault: [Project-Overview.md](docs/CaloLens-Vault/00-Home/Project-Overview.md)
- Tiến độ hiện tại: [Current-Progress.md](docs/CaloLens-Vault/00-Home/Current-Progress.md)
- Bản đồ kiến trúc: [System-Architecture.md](docs/CaloLens-Vault/02-Architecture/System-Architecture.md)
