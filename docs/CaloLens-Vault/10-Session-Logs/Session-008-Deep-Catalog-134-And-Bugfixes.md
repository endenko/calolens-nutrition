---
title: Session 008 — Deep 134-Item Catalog Upgrade, Fruit Edible-Basis & Matcher Bugfix
status: completed
phase: phase-12
created: 2026-12-27
updated: 2026-12-27
tags:
  - session-log
  - nutrition-database
  - bugfix
dependencies:
  - Session-007-Catalog-112-Foods
related_files:
  - backend/app/data/vietnamese_foods_seed.json
  - backend/app/services/nutrition_matcher.py
  - backend/app/services/clarification_engine.py
  - backend/app/services/portion_estimator.py
  - backend/app/repositories/sqlite_store.py
  - backend/app/api/v1/food.py
  - backend/tests/test_catalog_deep_134.py
verification_status: verified
---

# Session 008 — Deep 134-Item Catalog Upgrade, Fruit Edible-Basis & Matcher Bugfix

- **Ngày:** 2026-12-27
- **Yêu cầu người dùng:** *"Nâng cấp thêm thử đi ? Nâng cấp thêm chi tiết và kiểm thử tầm 90 món ăn việt nam từ hoa quả thường tới ẩm thực các thứ đi. Check cho kỹ và làm kỹ càng vào"*

## Các nâng cấp chính

1. **Mở rộng lên `134` món (`0.5.0-pending-review`, `24` hoa quả Việt Nam & nhiệt đới):**
   - **+6 trái cây:** Mận/Roi, Cóc xanh, Lê tươi, Dưa lưới, Na/Mãng cầu ta, Hồng xiêm/Sapoche.
   - **+16 món Việt hàng ngày:** Gà luộc (`vn_ga_luoc`, `165 kcal/100g`), Bánh mì patê, Bánh bao nhân thịt, Bún mọc, Mì vịt tiềm, Cháo sườn, Cơm rang dưa bò, Bò kho, Canh bí đỏ thịt bằm, Canh rau ngót thịt bằm, Đậu hũ sốt cà chua, Trứng vịt lộn, Trà chanh, Chè Thái, Sữa đậu nành, Bánh flan/Caramel.
2. **Sửa lỗi cực nghiêm trọng trong `nutrition_matcher.py` (tìm ra nhờ test sâu!):**
   - Trước đây khi chụp **Hủ tiếu Nam Vang + Sầu riêng + Bưởi + Măng cụt + Sinh tố bơ**, `resolve_counting_strategy()` đếm 3 trái cây là "nguyên liệu" của tô Hủ tiếu và **vứt bỏ hoàn toàn tô Hủ tiếu Nam Vang**.
   - **Đã sửa:** mọi item thuộc `drinks`, `fruits`, `packaged` (và `snacks` composite như `Chè ba màu`) luôn là món độc lập, không bao giờ bị coi là thành phần của món chính.
3. **Nâng cấp làm rõ khẩu phần (`clarification_engine.py`):**
   - Thêm **`edible_basis`** cho trái cây nhiều vỏ/hạt (vd. `Sầu riêng 300g cả vỏ/hạt → 96g → 141.1 kcal`, tránh tính vống `441.0 kcal` gấp 3.1 lần!).
   - Thêm **`broth_consumed`** cho Hủ tiếu, Bánh canh, Bún mọc, Bún cá, Mì vịt tiềm.
   - Thêm **`sweetness_level`** cho Sinh tố, Nước mía, Chè.
4. **Mở rộng `portion_estimator.py`:** tăng `_DEFAULT_SERVING_PRIORS` từ `12` → `58` mục món ăn & hoa quả Việt Nam.
5. **Đồng bộ seed idempotent & API danh mục (`sqlite_store.py`, `food.py`):**
   - `_seed_foods_if_empty()` chuyển sang `INSERT OR IGNORE` tự nạp thêm món mới vào DB sẵn có mà không ghi đè dữ liệu admin đã `verified`.
   - Thêm **`GET /api/v1/foods/categories`** trả số lượng món thực tế từng nhóm trong 16 nhóm.

## Xác minh

- `pytest backend/tests -v`: **58 passed, 1 warning in 6.31s**.
- `ruff check backend/app backend/tests ai datasets`: **All checks passed!**.
- `scripts/audit_models_and_nutrition.py`: **134/134 đạt Atwater (0 cờ cảnh báo)**.
- Graphify: **1,876 nodes, 3,972 edges, 124 communities** (`0` lỗi missing/dangling/collapsed).

Liên kết: [[Current-Progress]] · [[Session-007-Catalog-112-Foods]] · [[Nutrition-Matching]] · [[Unit-Tests]]
