---
title: Session 015 — CaloLens v9 (Recipe Builder, Holdout 6 Images & Negative Control)
status: completed
phase: phase-12
created: 2026-12-28
updated: 2026-12-28
tags:
  - session-log
  - recipe-builder
  - holdout-testing
  - vercel
dependencies:
  - Current-Progress
  - Session-014-Barcode-10Photos-v8
related_files:
  - deploy/cloudflare/assets/index.html
  - deploy/vercel/build_vercel.py
  - ai/inference/holdout_accuracy_test.py
  - ai/evaluation/holdout_6_images_report.json
  - scripts/test_holdout_data_edges.py
verification_status: verified
---

# Session 015 — CaloLens v9

## Nâng cấp chính
1. **Recipe Builder (`🍳 Công thức`, `#scan-pane-recipe`):** cho phép ghép nhiều nguyên liệu từ 170 món catalog, chỉnh gram trực tiếp, chia đều `1–20` phần ăn, giữ `null` khi toàn bộ nguyên liệu thiếu vi chất, có 3 mẫu sẵn (*Cơm gà tự nấu*, *Bánh mì chảo tại nhà*, *Sinh tố bơ ít đường*), lưu thành Combo hoặc lưu 1 phần vào nhật ký.
2. **Holdout 6 ảnh mới + Negative Control ngay trong AI Lab:** cập nhật KPI `VietTung04` **`11/11 (100% in-taxonomy)`** (`10` dev + `6` holdout), bảng đối chứng `Bánh cuốn 100.0%`, `Bún riêu 99.9%`, `Cá kho tộ 99.5%`, `Bánh mì chảo 47.9% (chặn OOD)`, `Chè ba màu 42.5% (chặn OOD)`, `UI phi thực phẩm 13.2% (chặn OOD, kcal=None)`.
3. **Sửa hiển thị nhãn DINO trên `banh_mi_caphe.jpg`:** làm sạch `"sauce bowl coffee glass"` → `"coffee glass"`.
4. **Deploy CaloLens v9 live:** `https://calolens-v6.vercel.app` (`version 0.9.0`, `schema 0.7.0`, `sw.js` `calolens-pwa-v9`).

## Kiểm thử
- **Live Vercel v9 E2E (`verify_live_v9.mjs`):** `v0.9.0`, chia phần *Sinh tố bơ* (`1 srv = 516.8` vs `2 srv = 258.4 kcal`), lưu *Bánh mì chảo* vào Trang chủ thành công, AI Lab hiển thị `11/11` & Holdout table, `0` JS error. Đã kiểm tra ảnh `v9_recipe_builder.png` & `v9_ailab_holdout.png`.
- **`verify_cloudflare_preview.py`:** `182/182` DOM IDs, `15/15` routes `200 OK`, `100%` parity Python↔JS.
- **`ruff check`:** `All checks passed!`.
- **Live edge-case data (`test_holdout_data_edges.py`):** `22/22 PASSED, 0 FAILED`.
- **Graphify:** đã cập nhật (`graphify-out/`).
