# CaloLens Database (Supabase PostgreSQL)

Thư mục này chứa migrations, seed data, RLS policies và PostgreSQL functions.

## Quy ước bắt buộc (bắt đầu triển khai từ Phase 03)

- Khóa chính: `UUID` (`gen_random_uuid()`).
- Kiểu số dinh dưỡng: `numeric` (không dùng float cho calories/macros).
- Mốc thời gian: `timestamptz`; lưu múi giờ người dùng trong `profiles`.
- Bảo mật: Bật Row Level Security (RLS) trên toàn bộ bảng dữ liệu cá nhân.
- Ảnh món ăn: Private storage buckets + temporary signed URLs.
- Reproducibility: Lưu nutrition snapshot trong `meal_items` để bữa ăn lịch sử không bị thay đổi khi bảng `food_nutrients` được cập nhật.
- Không commit file dump cơ sở dữ liệu thật hoặc thông tin cá nhân người dùng.

Xem thiết kế chi tiết 28 bảng và ERD tại [ERD.md](../docs/CaloLens-Vault/04-Database/ERD.md) và [Tables.md](../docs/CaloLens-Vault/04-Database/Tables.md).
