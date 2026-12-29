---
title: Session 017 — CaloLens v1.1 (Weight Trend Tracker & Deterministic Nutrition Assistant)
status: completed
phase: phase-12
created: 2026-12-28
updated: 2026-12-28
tags:
  - session-log
  - weight-tracker
  - nutrition-assistant
  - vercel
dependencies:
  - Current-Progress
  - Session-016-BeforeAfter-OCR-v10
related_files:
  - deploy/cloudflare/assets/index.html
  - deploy/vercel/build_vercel.py
  - scripts/verify_cloudflare_preview.py
  - graphify-out/graph.json
verification_status: verified
---

# Session 017 — CaloLens v1.1

## Nâng cấp chính (bổ sung vào tab `Thống kê` `#tab-stats`)
1. **`⚖️ Cân nặng & Xu hướng` (lưu cục bộ `localStorage`):**
   - Nhập cân nặng hằng ngày (`20–250 kg`), lưu theo ngày (`state.weights`) và mục tiêu tham khảo (`state.weightGoal`).
   - Vẽ biểu đồ đường SVG (`<polyline>`) kèm các điểm đánh dấu, đường mục tiêu nét đứt, độ lệch cân nặng (`delta`) và chỉ số **BMI tham khảo (phi y tế)** khi có chiều cao ở tab `Cá nhân`.
2. **`💡 Trợ lý dinh dưỡng (dữ liệu thật)` (deterministic, không bịa AI):**
   - 5 câu hỏi nhanh dựa trực tiếp trên nhật ký thật & 170 món catalog:
     - `protein_today` (*Hôm nay đủ đạm chưa?*)
     - `high_protein` (*Món giàu đạm ít calo?*) — Top 5 tỷ lệ đạm/100 kcal
     - `light_breakfast` (*Bữa sáng < 400 kcal?*) — lọc theo phần ăn `120–400 kcal`
     - `week_summary` (*Tổng kết 7 ngày?*) — không tính ngày trống là 0
     - `allergy_check` (*Kiểm tra dị ứng?*) — đối chiếu sở thích/dị ứng của người dùng
   - Ô hỏi tự do gọi `/api/v1/foods/search` để tra cứu năng lượng/macro/khẩu phần chính xác.
3. **Sửa lỗi hiển thị phát hiện khi kiểm thử live:**
   - Khắc phục lặp `"1 1 mẹt vừa"` khi `serving_units[0].label_vi` đã bắt đầu bằng chữ số → hiển thị đúng `"1 mẹt vừa (380 g) ≈ 638 kcal"`.
4. **Deploy CaloLens v1.1 live:** `https://calolens-v6.vercel.app` (`version 1.1.0`, `schema 0.7.0`, `sw.js` `calolens-pwa-v11`, đã dọn `.env.local`).

## Kiểm thử
- **Live Vercel v1.1 E2E (`verify_live_v11.mjs`):** `/health v1.1.0`, `170` foods, search `'bún đậu'` → `vn_bun_dau_mam_tom`, Weight SVG polyline `3` điểm (`65.2 → 64.9 → 64.6`, delta `-0.6 kg từ 12-26`), đường mục tiêu `62 kg`, `localStorage` persisted `3` bản ghi, đủ `5/5` nút Q&A nhanh + hỏi tự do `"Bao nhiêu calo trong bún đậu?"` → `168 kcal / 100 g · 1 mẹt vừa (380 g) ≈ 638 kcal`, `0` JS error. Đã kiểm tra ảnh `v11_stats_weight_qa.png` & `v11_stats_top.png`.
- **`verify_cloudflare_preview.py`:** `207/207` DOM IDs (`0` missing), `15/15` routes `200 OK`, `100%` parity.
- **`ruff check`:** `All checks passed!`.
- **Graphify (`scripts/update_graph.ps1`):** `2,130` nodes, `4,579` edges, `135` communities (`0` missing/dangling/collapsed edges, `2` self-loops).

## Hạn chế báo cáo trung thực
- Cân nặng và lịch sử chỉ lưu cục bộ (`localStorage` trên trình duyệt/thiết bị); chưa đồng bộ Supabase cloud.
- BMI và nhận xét chỉ mang tính tham khảo phi y tế.
- Chưa cấu hình `GEMINI_API_KEY` / `OPENAI_API_KEY` trên production nên trợ lý chạy deterministic 100% từ dữ liệu thật.
