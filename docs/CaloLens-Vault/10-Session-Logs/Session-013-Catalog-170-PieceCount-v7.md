---
title: Session 013 — CaloLens v7 (170 Foods, Piece-Count Clarification, Scoped DINO & 10-Photo Benchmark)
status: completed
phase: phase-12
created: 2026-12-28
updated: 2026-12-28
tags:
  - session-log
  - catalog-170
  - clarification
  - grounding-dino
  - vercel
dependencies:
  - Current-Progress
  - Session-012-Vercel-DepthV2-v6
related_files:
  - backend/app/data/vietnamese_foods_seed.json
  - backend/app/services/portion_estimator.py
  - backend/app/services/vietnamese_search.py
  - backend/app/services/clarification_engine.py
  - backend/app/services/hybrid_router.py
  - backend/tests/test_v7_upgrades.py
  - ai/inference/batch_10_photos_benchmark.py
  - ai/inference/dino_scoped_verify.py
  - scripts/expand_catalog_170.py
  - scripts/audit_all_150_foods.py
  - scripts/stress_test_regional_dishes.py
verification_status: verified
---

# Session 013 — CaloLens v7

## Nâng cấp đã thực hiện
1. **Mở rộng catalog Việt Nam `150 → 170 món / 16 nhóm` (`schema 0.7.0`):** bổ sung trọn vẹn **20 món/đồ uống phổ biến** bị phát hiện thiếu ở `stress_test_regional_dishes.py` (`cơm chiên Dương Châu`, `bún thang`, `bún ốc`, `cháo vịt`, `cơm niêu`, `cơm cháy kho quẹt`, `bánh mì chảo`, `lẩu Thái`, `lẩu gà lá é`, `gỏi gà xé phay`, `gỏi ngó sen`, `bò lá lốt`, `bò né`, `ốc luộc`, `cà phê đen đá`, `trà tắc`, `bạc xỉu`, `matcha latte`, `bánh tráng phơi sương`, `chè bưởi`), giữ `null` cho vi chất chưa xác minh, 100% đạt kiểm định Atwater.
2. **Sửa 3 lỗi tìm kiếm & khẩu phần:**
   - Khớp **ranh giới từ** trong `portion_estimator.py` (sửa lỗi `Mayonnaise → "na" = 748 kcal` xuống `15 g = 102 kcal` + phủ prior riêng cho toàn bộ **170/170 món**).
   - Đồng âm `dừa → vn_nuoc_dua_tuoi`, `dứa → vn_dua_thom`; `banh mi → vn_banh_mi_thit`.
   - Khớp **đầu từ** trong `vietnamese_search.py` (loại bỏ `ốc luộc → cơm nấu nước luộc gà` & `bò né → nước dùng phở bò`), khóa fallback tiền tố cho `fruits`/`drinks` (`Chuối tiêu → vn_chuoi`, không còn kéo `cháo vịt → cháo gà`).
3. **Hỏi số lượng (`item_count`) trong `clarification_engine.py`:** sửa lỗi thực tế `Gỏi cuốn` (`1 cuốn = 80 g / 100 kcal` → hỏi *"Bạn đã ăn khoảng mấy cuốn?"*, `4 cuốn = 320 g / 400 kcal`) cùng `chả giò`, `nem rán`, `nem nướng`, `nem chua`, `bánh khọt`, `bánh căn`, `bánh bột lọc`, `bánh bèo`, `bò lá lốt`, `bò bía`. Đồng bộ Python↔JS trong `build_vercel.py` và `build_worker.py`.
4. **Scoped Grounding DINO + `text_labels` + `LOW_CONF_OOD_THRESHOLD = 0.55`:** thêm `DINO_PROMPT_PROFILES` (`viet_meal`, `street_food`, `produce_fruits`), map `coffee glass` / `black coffee` / trái cây nhiệt đới, sửa `FutureWarning` & lỗi cắt chữ `##th soup`. Chạy đối chứng `ai/inference/dino_scoped_verify.py`: `trai_cay_nhiet_doi.jpg` giảm mạnh false positive (`baguette 59%` & `fried egg 54%` biến mất, chỉ còn `watermelon 66%`), `banh_xeo.jpg` `15 → 4` boxes, `banh_mi_caphe.jpg` `13 → 4` boxes.
5. **Deploy CaloLens v7 live:** `https://calolens-v6.vercel.app` (`version 0.7.0`, `schema 0.7.0`, `170 món`, **bảng benchmark 10 ảnh thật** ngay trong tab AI Lab).
6. **Unit tests mới:** `backend/tests/test_v7_upgrades.py` (`item_count` + `low_confidence_ood_warning` + `coffee glass`).

## Ghi chú trung thực
- Grounding DINO Tiny vẫn có false positive trên bánh xèo (`coffee glass 68%`, `baguette 58%`) và chưa nhận được sầu riêng/xoài/thanh long cắt lát.
- `VietTung04` đúng `8/8 (100%)` trong 38 lớp nhưng sai OOD ở `Cơm gà + Trà sữa` (`Xôi xéo 93.3%`, tự tin cao) và `Đĩa trái cây` (`Bánh pía 24.2%`, bị chặn bởi ngưỡng `0.55`).
