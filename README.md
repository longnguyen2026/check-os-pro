# LONG PRO HARDWARE DIAGNOSTIC v1.4

Bản 1.4 bổ sung xuất báo cáo tổng hợp XML và HTML một trang.

## Cài đặt từ GitHub

Upload toàn bộ 5 tệp trong repository `longnguyen2026/hardware-diagnostic`, nhánh `main`, sau đó chạy:

```bash
curl -fsSL https://raw.githubusercontent.com/longnguyen2026/check-os-pro/main/install.sh | bash
```

Chạy:

```bash
longpro-diagnostic
```

# Chạy kiểm tra ổ cứng
````bash
bash <(curl -fsSL https://raw.githubusercontent.com/longnguyen2026/check-os-pro/main/check-disk.sh)
````

## Tệp báo cáo

Mỗi lần chọn kiểm tra toàn bộ, chương trình tạo:
- `FULL-REPORT.xml`: dữ liệu có cấu trúc, UTF-8, chứa nội dung các báo cáo TXT.
- `FULL-REPORT.html`: một trang HTML tổng hợp toàn bộ nội dung, có nút in hoặc lưu PDF.
- `BAO-CAO-PHAN-TICH-TIENG-VIET.txt`: nhận định và hướng xử lý tiếng Việt.
- Các tệp TXT chi tiết và log kỹ thuật.

## Thư mục lưu

`~/LONG-PRO-DIAGNOSTIC/YYYY-MM-DD_HHMMSS/`

## Yêu cầu và lưu ý

- Python 3 (thư viện chuẩn, không cần cài thêm package) để tạo XML/HTML.
- Các dòng log nguyên bản bằng tiếng Anh vẫn được giữ lại nhằm bảo toàn thông tin kỹ thuật; phần giải thích tiếng Việt được đặt trước nội dung gốc.
- Nhãn mức độ trong HTML chỉ là phân loại từ khóa tự động, không phải kết luận chắc chắn.
- Xem lại dữ liệu trước khi chia sẻ vì báo cáo có thể chứa hostname, model thiết bị và nhật ký hệ thống.


## Mở báo cáo HTML từ menu

Sau khi chạy kiểm tra toàn bộ (mục 1), quay lại menu và chọn:

`8. Mở báo cáo HTML bằng trình duyệt`

Chương trình sẽ tìm và mở `FULL-REPORT.html` mới nhất trong thư mục báo cáo bằng trình duyệt mặc định, kể cả báo cáo được tạo ở lần chạy trước. Nếu chưa có báo cáo, chương trình sẽ hướng dẫn chạy kiểm tra toàn bộ trước.
