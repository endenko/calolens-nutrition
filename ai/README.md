# CaloLens AI Research Module

Tách biệt hoàn toàn khỏi dịch vụ ứng dụng (`backend/`) và giao diện (`apps/mobile/`).

## Đề tài nghiên cứu đề xuất

> **A Multimodal Framework for Vietnamese Food Recognition and Calorie Estimation Using RGB Images, Instance Segmentation and Depth Information**

## Quy tắc nghiên cứu bắt buộc

- Ground truth khối lượng (gram) phải cân bằng cân bếp thực tế; phân biệt rõ khối lượng đo đạc với giá trị dinh dưỡng tham chiếu.
- Chống rò rỉ dữ liệu (data leakage): tất cả ảnh của cùng một bữa ăn vật lý phải nằm trong cùng một tập (`train` / `val` / `test`).
- Dùng chung tập `test` cho mọi mô hình so sánh; chỉ đánh giá cuối cùng sau khi chốt cấu hình.
- Dùng các seed `0`, `1`, `2` cho thí nghiệm có huấn luyện khi khả thi; báo cáo `mean ± std`.
- Tắt dropout khi validation/test; không dùng TTA trừ khi khai báo là điều kiện thí nghiệm riêng.
- Không bao giờ bịa kết quả thực nghiệm.

Xem chi tiết danh sách thí nghiệm tại [configs/experiments.yaml](configs/experiments.yaml) và tài liệu [Model-Evaluation.md](../docs/CaloLens-Vault/03-AI-Research/Model-Evaluation.md).
