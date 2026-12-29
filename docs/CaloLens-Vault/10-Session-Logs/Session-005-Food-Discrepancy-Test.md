---
title: Session 005 — Multi-Dish Accuracy Upgrades & Calorie Discrepancy Test
status: completed
phase: phase-12
created: 2026-12-27
updated: 2026-12-27
tags:
  - session-log
  - nutrition-accuracy
  - discrepancy-test
dependencies:
  - Session-004-Upgrades
related_files:
  - backend/app/data/vietnamese_foods_seed.json
  - backend/app/services/nutrition_matcher.py
  - backend/app/services/clarification_engine.py
  - scripts/run_food_demo.py
  - backend/tests/test_discrepancy_and_samples.py
verification_status: verified
---

# Session 005 — Multi-Dish Accuracy Upgrades & Calorie Discrepancy Test

- **Ngày:** 2026-12-27
- **Yêu cầu người dùng:** *"Nâng cấp thử và tự chạy vài hình ảnh như mỳ quảng,..v.v tính toán calo xem như nào có bị chênh lệch hay gì k"*

## Các nâng cấp & sửa lỗi sai số

1. **Bổ sung 11 bản ghi thành phần riêng (`vietnamese_foods_seed.json`, `schema_version: 0.3.0`, tổng 78 bản ghi):**
   `vn_soi_mi_quang`, `vn_banh_pho`, `vn_bun_tuoi`, `vn_trung_luoc`, `vn_dau_phong_rang`, `vn_banh_trang_nuong`, `vn_nuoc_dung_mi_quang`, `vn_nuoc_dung_pho`, `vn_rau_song`, `vn_cha_lua`, `vn_com_ga_vang`. Giữ `null` cho vi chất chưa xác minh.
2. **Sửa lỗi rơi đồ uống khi quét nhiều món (`nutrition_matcher.py`):**
   - Các món composite độc lập thuộc nhóm `drinks`, `fruits`, `snacks`, `packaged` (như **Trà sữa**) luôn được giữ lại khi tách thành phần món chính (trước đây bị bỏ rơi gây sai lệch **-416.0 kcal**).
   - Ưu tiên bản ghi thành phần (`is_composite_dish=false`) khi bằng điểm khớp tên.
   - Bổ sung hàm `compare_composite_vs_components()`.
3. **Hiệu chỉnh hệ số làm rõ khẩu phần (`clarification_engine.py`):**
   - `broth_consumed`: áp dụng `0.0/0.4/0.8/1.0` khi là thành phần nước dùng riêng; áp dụng hệ số theo món (`phở`/`mì quảng`: `0.88–1.0`, `bún bò`: `0.84–1.0`) khi là tô composite thay vì cắt phẳng `0.70`.
   - `milk_tea_sugar`: hiệu chỉnh `0% -> 0.68`, `30% -> 0.78`, `50% -> 0.85`, `70% -> 0.92`, `100% -> 1.0`.
   - Nhận diện cả chính tả `mỳ quảng` và `mì quảng`.

## Kết quả chạy `scripts/run_food_demo.py` trên 4 ảnh mẫu

| Ảnh mẫu | QC Pillow | Composite (g) | Composite (kcal) | Thành phần (g) | Thành phần (kcal) | Chênh lệch | Sau làm rõ |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `mi_quang.jpg` | `pass` (1024×1024, sharp 2278.8) | 400 g | 500.0 | 445 g | 585.3 | **+85.3 (+17.1%)** | 540.3 (không ăn nước dùng) |
| `com_tam_suon_trung.jpg` | `pass` (1152×864, sharp 1753.0) | 400 g | 740.0 | 440 g | 739.9 | **-0.1 (0.0%)** | 664.6 (ít cơm, 1 phần nước mắm) |
| `pho_bo.jpg` | `pass` (1152×864, sharp 2775.7) | 500 g | 440.0 | 550 g | 410.2 | **-29.8 (-6.8%)** | 360.2 (không ăn nước dùng) |
| `com_ga_tra_sua.jpg` | `pass` (1152×864, sharp 2163.4) | 380 g | 638.4 | 405 g + 520 g | 611.8 + 416.0 = **1027.8** | **-26.6 (-4.2%)** (món chính) | 951.8 (ly 500 ml, 50% đường) |

> **Lưu ý trung thực:** `.env` chưa có `GEMINI_API_KEY` / `OPENAI_API_KEY`; provider fail-closed trả `HTTP 503 AI_PROVIDER_UNCONFIGURED`. Danh sách thành phần trong demo là fixture đánh giá đối chiếu đúng vật thể hiển thị trên 4 ảnh mẫu, không phải kết quả VLM trực tiếp.

## Kiểm thử & Xác minh

- `pytest backend/tests -v`: **43 passed, 1 warning**.
- `ruff check backend/app backend/tests ai datasets`: **All checks passed!**
- `ruff check --select E,F,W,B --line-length 100 scripts/run_food_demo.py`: **All checks passed!**

Liên kết: [[Current-Progress]] · [[Session-004-Upgrades]] · [[Nutrition-Matching]] · [[Unit-Tests]]
