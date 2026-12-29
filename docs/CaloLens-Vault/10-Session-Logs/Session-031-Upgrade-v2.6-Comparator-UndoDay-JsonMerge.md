---
title: Session 031 — CaloLens v2.6 Upgrade (9th Mode Food Comparator, Clear-Day Undo, Merge-Safe JSON Import & 100 Tests)
status: completed
phase: phase-12
created: 2026-12-30
updated: 2026-12-30
tags:
  - session-log
  - v2.6
  - comparator
  - backup
  - testing
dependencies:
  - Session-030-BigUpdate-v2.5-CustomFoods-Filter-Tags
related_files:
  - deploy/cloudflare/assets/index.html
  - deploy/vercel/build_vercel.py
  - backend/tests/test_v26_features.py
  - README.md
  - graphify-out/graph.json
verification_status: verified
---

# Session 031 — CaloLens v2.6.0

## Các nâng cấp đã triển khai

1. **Chế độ quét thứ 9 — `⚖️ So sánh 2 món` (`#scan-pane-compare`, `/?tab=scan&mode=compare`):**
   - Chọn 2 món bất kỳ trong `170` món + 3 preset nhanh (`Phở bò vs Bún bò Huế`, `Cơm tấm vs Cơm gà`, `Trà sữa vs Cà phê sữa`).
   - Chuyển đổi `Trên 100 g` / `1 khẩu phần mặc định`, đánh dấu `✓` rõ ràng, giữ nguyên `—` khi `null`, kèm nút thêm nhanh A/B.
2. **Nút `Xóa ngày` trên Nhật ký (`#btn-clear-day`) kèm Hoàn tác 5 giây (`#btn-undo-day`).**
3. **Nâng cấp khôi phục JSON (`inp-import`) an toàn hơn:** gộp chống trùng cả `customFoods`, `favorites`, `barcodeCache`, và `aiScanHistory` (không làm mất dữ liệu cá nhân khi nạp bản backup cũ).
4. **Cập nhật thông báo `#btn-bell` (bỏ nhãn cũ `CaloLens v7`) và `#btn-open-guide` (`9 chế độ quét`).**
5. **Đạt mốc `100` pytest tests** nhờ [test_v26_features.py](file:///c:/Users/Admin/Downloads/Project(2)Stillinthinking/backend/tests/test_v26_features.py) (`4` test mới).
