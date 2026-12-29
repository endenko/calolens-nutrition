# CaloLens Datasets

Thư mục quản lý metadata, manifest, annotation schema và script chuẩn bị/kiểm tra dữ liệu món ăn.

## Quy tắc bảo mật & chống rò rỉ dữ liệu

- **KHÔNG commit** ảnh thô (`datasets/raw/`), dữ liệu cá nhân (`datasets/private/`) hoặc trọng số mô hình lên Git.
- Không sử dụng ảnh người dùng để huấn luyện mô hình chung nếu chưa có sự đồng ý rõ ràng (`user_consents`).
- Giữ mọi ảnh cùng một bữa ăn vật lý trong cùng một split (`train` / `val` / `test`).
- Luôn kiểm tra giấy phép (license) và ghi nguồn cho mọi tập dữ liệu công khai.
