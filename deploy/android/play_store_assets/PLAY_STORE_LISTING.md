# Hồ sơ Đăng tải Google Play Console (CH Play) — CaloLens v1.5.0

## 1. Thông tin cơ bản (Store Listing)
- **App name (≤ 30 ký tự):** `CaloLens: Quét món & Calo` *(25 ký tự)*
- **Short description (≤ 80 ký tự):** `Chụp món Việt, quét mã vạch, đọc nhãn OCR và theo dõi dinh dưỡng minh bạch.` *(75 ký tự)*
- **Package ID:** `com.calolens.app`
- **Category:** Health & Fitness
- **Version Name / Code:** `1.5.0` / `15`
- **Privacy Policy URL (LIVE):** `https://calolens-v6.vercel.app/privacy`
- **Digital Asset Links URL (LIVE):** `https://calolens-v6.vercel.app/.well-known/assetlinks.json`

## 2. Full Description (tiếng Việt)
```text
CaloLens — Chụp món ăn, hiểu dinh dưỡng.

Ứng dụng theo dõi dinh dưỡng ưu tiên ẩm thực Việt Nam, thiết kế tối giản, hoạt động ngoại tuyến (Offline-first) và cam kết trung thực dữ liệu.

TÍNH NĂNG CHÍNH:
• 170 món ăn, hoa quả nhiệt đới & thành phần Việt Nam (có/không dấu, phân biệt đồng âm bơ/bò, dừa/dứa, cơm chay/cơm cháy).
• 8 chế độ quét & nhập món: Kiểm tra chất lượng ảnh (QC độ nét/ánh sáng), 10 ảnh món Việt mẫu có ghim phân vùng, AI Lab so sánh 5 dòng model Apache-2.0 & Depth Anything V2, Trước/Sau bữa ăn, Quét mã vạch live (Open Food Facts), Ghép công thức nhiều nguyên liệu, Tìm kiếm nhanh bằng giọng nói tiếng Việt (vi-VN) và Đọc nhãn dinh dưỡng OCR song ngữ Việt/Anh.
• Minh bạch sai số: Mọi giá trị thiếu luôn giữ nguyên "—" (không bao giờ ép thành 0). Kết quả ước tính luôn hiển thị khoảng ±15% kèm câu hỏi làm rõ khẩu phần (ít/nhiều cơm, mức đường trà sữa, số cuốn gỏi cuốn, phần ăn được vs cả vỏ).
• Theo dõi dài hạn: Nhật ký theo buổi (Sáng/Trưa/Tối/Phụ), nhân bản bữa ăn "Ăn lại", ghi chú món, Hoàn tác khi xóa, Thống kê Tuần/Tháng/Năm, ngưỡng tham khảo vi chất WHO, biểu đồ xu hướng cân nặng & BMI tham khảo phi y tế.
• Trợ lý dinh dưỡng dữ liệu thật (không bịa AI): trả lời trực tiếp từ nhật ký của bạn và catalog 170 món.
• Nhắc uống nước cục bộ, xuất CSV Excel UTF-8, xuất báo cáo HTML/PDF in được, sao lưu & khôi phục JSON chống trùng lặp.

LƯU Ý QUAN TRỌNG:
Các chỉ số năng lượng, khẩu phần, BMI và ngưỡng tham khảo WHO chỉ nhằm mục đích theo dõi cá nhân phi y tế, không thay thế chẩn đoán hay tư vấn bác sĩ.
```

## 3. Release Notes (v1.5.0)
```text
• Bổ sung Hoàn tác (Undo) 5 giây khi xóa món ăn.
• Bổ sung phím tắt Android thứ 4: Quét mã vạch (/?tab=scan&mode=barcode).
• Bổ sung Feature Graphic (1024×500), og:image chia sẻ Zalo/Facebook, robots.txt và 6 ảnh chụp màn hình chuẩn điện thoại.
• Trang Chính sách quyền riêng tư song ngữ Việt/Anh tại /privacy.
• Onboarding 3 bước, nút "Ăn lại", ghi chú bữa ăn và cache offline trọn 10 bản đồ Depth V2.
```

## 4. Assets đồ họa (đã tạo sẵn trong thư mục này)
- **App Icon (512×512 PNG):** `deploy/cloudflare/assets/icon-512.png`
- **Feature Graphic (1024×500 PNG):** `deploy/android/play_store_assets/feature-graphic-1024x500.png`
- **6 Ảnh chụp màn hình điện thoại (`780×1688` PNG, chuẩn 9:19.5):** `deploy/android/play_store_assets/screenshots/01_*.png` → `06_*.png`

## 5. Bảng khai báo Data Safety (khớp `/privacy`)
| Hạng mục | Trả lời trên Play Console | Ghi chú |
|---|---|---|
| Thu thập dữ liệu lên máy chủ riêng | **Không** | Nhật ký, cân nặng, nước uống lưu `localStorage` trên thiết bị. |
| Chia sẻ dữ liệu bên thứ ba | **Không** | Chỉ gửi mã vạch GS1 ẩn danh tới Open Food Facts khi người dùng quét. |
| Ảnh/Camera | **Chỉ xử lý tạm trên máy khi người dùng chọn** | Không tải toàn bộ thư viện ảnh, không huấn luyện AI. |
| Quảng cáo / Tracking | **Không** | Không chứa AdMob, Analytics hay SDK bên thứ ba. |
| Xóa dữ liệu | **Có** | Cá nhân → Xóa toàn bộ nhật ký cục bộ / gỡ app. |

## 6. Checklist 6 bước nộp lên CH Play
1. Đăng ký **Google Play Console** (**25 USD** phí một lần) & xác minh danh tính.
2. Tạo app mới với Package ID `com.calolens.app` (chọn **Google Play App Signing**).
3. Vào **Closed testing → Create new release**, upload **`deploy/android/CaloLens-v1.3.aab`** *(bản TWA đã ký hợp lệ SHA-256 `F1:6F:CE:7C:...`, tự động tải giao diện v1.5.0 mới nhất; nên tạo release keystore riêng khi mở Production dài hạn)*.
4. Dán nội dung Store Listing, Feature Graphic, Icon `512×512`, 6 screenshots và Privacy Policy URL `https://calolens-v6.vercel.app/privacy`.
5. Hoàn thành Data Safety, Content Rating (IARC — thường `3+`), Target Audience.
6. *(Tài khoản cá nhân mới)* Mời tối thiểu **12 tester opt-in liên tục 14 ngày**, sau đó nhấn **Apply for production**.
