---
title: Session 007 — Expanded 112-Item Vietnamese Food & Fruit Catalog Audit
status: completed
phase: phase-12
created: 2026-12-27
updated: 2026-12-27
tags:
  - session-log
  - nutrition-database
  - vietnamese-foods
dependencies:
  - Session-006-Model-Audit-And-Pipeline-Upgrade
related_files:
  - backend/app/data/vietnamese_foods_seed.json
  - backend/app/services/vietnamese_search.py
  - backend/tests/test_vietnamese_catalog_112.py
verification_status: verified
---

# Session 007 — Expanded 112-Item Vietnamese Food & Fruit Catalog Audit

- **Ngày:** 2026-12-27
- **Yêu cầu người dùng:** *"Nâng cấp thêm chi tiết và kiểm thử tầm 90 món ăn việt nam từ hoa quả thường tới ẩm thực các thứ đi. Check cho kỹ và làm kỹ càng vào"*

## Các nâng cấp đã thực hiện

1. **Mở rộng catalog lên `112` món ăn, hoa quả & thành phần (`vietnamese_foods_seed.json`, `schema_version: 0.4.0`):**
   - **+13 hoa quả Việt Nam & nhiệt đới (tổng 18 loại):** Cam tươi, Bưởi, Ổi, Dứa/Thơm/Khóm, Sầu riêng, Mít chín, Chôm chôm, Nhãn, Vải thiều, Bơ sáp, Đu đủ chín, Măng cụt, Nho tươi — mỗi loại đều khai báo `edible_portion_ratio` thực tế (vd. sầu riêng `0.32`, măng cụt `0.32`, mít `0.38`, chôm chôm `0.48`, nhãn `0.55`, vải `0.60`, bưởi `0.62`).
   - **+21 món ẩm thực, ăn sáng, canh, ăn vặt & đồ uống:** Xôi xéo, Xôi mặn, Cháo gà, Bánh cuốn nhân thịt, Bánh chưng/bánh tét, Bún đậu mắm tôm, Bún cá, Hủ tiếu Nam Vang, Bánh canh cua, Bánh bèo chén, Bánh bột lọc, Gỏi cuốn tôm thịt, Chả giò/Nem rán, Chè ba màu, Thịt kho tàu, Cá kho tộ, Canh chua cá, Rau củ luộc thập cẩm, Nước mía, Nước dừa tươi, Sinh tố bơ.
   - Giữ `null` cho vi chất chưa xác minh, giữ `verification_status: "pending_review"`.
2. **Sửa lỗi va chạm từ đồng âm tiếng Việt (`vietnamese_search.py`):**
   - Kiểm tra tự động trên toàn bộ **112** món phát hiện **1 va chạm thật**: alias `"bò"` (`vn_thit_bo_xao`) bị `vn_bo_trai` (`"Bơ sáp"`) chiếm do bằng điểm `85 == 85` sau khi bỏ dấu.
   - Nâng cấp thang điểm thưởng dấu tiếng Việt (`exact name_vi: +10`, `exact alias: +8`, `startswith: +4`, `substring: +2`) → **0 va chạm tên & alias trên toàn bộ 112 món**.
3. **Kiểm thử toàn diện ([test_vietnamese_catalog_112.py](../../backend/tests/test_vietnamese_catalog_112.py)):**
   - Schema, uniqueness (`food_id`, `source_record_id`), `edible_portion_ratio`, `serving_units` conversion & `Decimal` macro scaling (giữ nguyên `None`).
   - Atwater consistency (`4P + 4C + 9F`): **112/112 đạt chuẩn (0 cờ cảnh báo)**.
   - 0 lỗi khớp tên có dấu, 0 lỗi khớp tên không dấu, 0 va chạm alias.
   - Phân biệt từ đồng âm & tên vùng miền (`bơ`/`bò`, `dứa`/`thơm`/`khóm`/`dưa leo`, `nước dừa`/`nước mía`, `nem rán`/`chả giò`/`chả lụa`).
   - Phân trang vượt mốc 100 món (`page=1: 100`, `page=2: 12`), `_list_all_foods()` trả đủ 112 món.
   - Multi-dish combo: `Bún đậu mắm tôm` + thành phần + `Nước mía` + `Chè ba màu` + `Ổi` → giữ nguyên đồ uống, chè & trái cây, tính đúng **`1147.6 kcal`**.

## Kết quả xác minh

- `pytest backend/tests -v`: **53 passed, 1 warning**.
- `ruff check backend/app backend/tests ai datasets`: **All checks passed!**.
- `scripts/audit_models_and_nutrition.py`: **112/112 đạt Atwater, 0 cờ cảnh báo**.
- Graphify: **1,861 nodes, 3,900 edges, 124 communities** (`0` lỗi missing/dangling/collapsed).

Liên kết: [[Current-Progress]] · [[Session-006-Model-Audit-And-Pipeline-Upgrade]] · [[Unit-Tests]] · [[Nutrition-Matching]]
