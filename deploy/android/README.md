# CaloLens Android APK & Google Play (CH Play) Guide

## 1. Tải APK cài thử trực tiếp (miễn phí)
- Bản **CaloLens TWA APK** được đóng gói tự động bằng Google Bubblewrap từ `https://calolens-v6.vercel.app` (chứa đủ 170 món Việt, 8 chế độ quét, 10 ảnh thật + Depth V2, Barcode live, OCR nhãn, Công thức, Trước/Sau, Cân nặng, Trợ lý dinh dưỡng, Báo cáo PDF & Nhắc uống nước).
- Repo đóng gói APK: `https://github.com/endenko/calolens-android-apk`
- Trang tải bản mới nhất: `https://github.com/endenko/calolens-android-apk/releases/latest`
- Trên điện thoại Android: tải `CaloLens-v1.3.apk` → mở file → cho phép **Cài đặt ứng dụng không xác định** → Cài đặt.

## 2. Đăng lên Google Play (CH Play)
Không thể tự xuất bản lên CH Play khi chưa có tài khoản nhà phát triển trả phí của bạn:
1. Đăng ký **Google Play Console** (**25 USD** phí một lần) và hoàn tất xác minh danh tính.
2. Tạo **release keystore cố định** trên máy cá nhân (tuyệt đối không commit file `.jks`/mật khẩu lên Git).
3. Lấy **SHA-256 fingerprint** của keystore và thay vào `deploy/vercel/build_vercel.py` (`ASSETLINKS`), sau đó deploy lại để `https://calolens-v6.vercel.app/.well-known/assetlinks.json` xác thực fullscreen không còn thanh URL Chrome.
4. Upload file **`CaloLens-v1.3.aab`** (Android App Bundle) trong **Google Play Console → Testing → Closed testing**.
5. Chuẩn bị **Privacy Policy URL**, biểu mẫu **Data Safety**, **5 ảnh chụp màn hình điện thoại**, icon `512×512` (`deploy/cloudflare/assets/icon-512.png`).
6. Tài khoản cá nhân mới của Google Play yêu cầu **tối thiểu 12 tester opt-in liên tục trong 14 ngày** trước khi xin mở Production.

## 3. Build APK Flutter thuần (`apps/mobile/`)
Khi bạn cài Flutter SDK hoặc đẩy repo chính lên GitHub, chạy workflow `.github/workflows/build_flutter_apk.yml` trong tab **Actions**.
