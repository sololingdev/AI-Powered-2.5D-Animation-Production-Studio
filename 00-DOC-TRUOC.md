# Mây 2.5D Studio · v3.2 Preview có lời dẫn

Mở [phim mẫu](samples/preview-narration/video.mp4) và [hướng dẫn lời dẫn](HUONG-DAN-LOI-DAN.md) trước. Mở [kết quả kiểm tra](qa/releases/preview-narration/README.md) để xem phạm vi và giới hạn. Phần dưới giữ lại thông tin của các gói trước.

# Mây 2.5D Studio v3.2 Preview

Mở [hướng dẫn bản thử](HUONG-DAN-32.md) trước. Mốc đã qua kiểm thử là **v3.1**. Mốc v3.2 đang chờ bộ ảnh độc lập và chấm mù. Xem [phiếu nghiệm thu](qa/releases/v3.2/ACCEPTANCE.md). Dữ liệu của bản trước được giữ bên dưới.

# Mây 2.5D Studio v3.0

Mở ngay hai tập **Chiếc đèn nhỏ** và **Ngôi sao đi lạc** trong `samples/v3.0/videos/tap-01` và `tap-02`. Mỗi thư mục có MP4, Blender, SRT, ảnh bìa, bảng phân cảnh, kế hoạch và biên nhận. Linh mặc áo xanh, Mây mặc áo cam. Tập 2 đảo vai nói đầu tiên để kiểm tra nhận dạng. Giọng Linh là giọng tổng hợp. Mây diễn bằng nét mặt và phụ đề vì phần tạo âm thanh của vai này bị chặn.

## Khởi động

1. Giải nén trọn thư mục May25. Cài Python 3.11 hoặc 3.12, Blender 4.3.2 và FFmpeg có ffprobe. Thêm các chương trình vào PATH hoặc đặt biến BLENDER_BIN nếu cần chỉ rõ Blender.
2. Windows mở **Mo-May.cmd**. Linux và macOS chạy `bash Mo-May.sh`. Lần đầu cần Internet để cài các gói Python. Có thể tự cài với `python -m pip install -r requirements-studio.txt` và chạy `python may.py doctor`, rồi `python may.py ui`.
3. Chọn **Xuất nhiều tập**. Dán nội dung `projects/star/story.txt`, chọn **Tách, kiểm tra và lưu các tập**. Kiểm tra thứ tự và bấm bắt đầu. Chế độ này dùng đạo diễn tự động. Muốn giữ tạo hình mẫu, nạp `projects/star/registry.json` vào danh sách nhân vật trước khi tách.
4. Để dựng đúng bản demo gồm các chỉnh sửa diễn xuất, góc máy, đạo cụ và bốn câu thu âm, chạy lệnh bên dưới từ thư mục May25 bằng Python đã cài đủ gói.

```sh
python -m studio.series --input projects/star/story.txt --registry projects/star/registry.json --directions projects/star/directions.json --allow-silent --title "Mây và Linh" --out build/my-star --produce --quality demo
```

Video nằm trong `build/my-star/videos`. Muốn thử nhanh, đổi `demo` thành `draft`. Dùng thư mục đầu ra riêng cho từng bản thảo vì chạy lại sẽ tạo lại kế hoạch. Không sửa trực tiếp bản đóng gói.

## Bàn giao kỹ thuật

- Đọc [hướng dẫn v3](HUONG-DAN-V3.md) và [nghiệm thu](NGHIEM-THU-V3.md) để biết giới hạn, lệnh và cách kiểm tra.
- Mã cũ, dự án v2 và `legacy` được giữ để đối chiếu. [Bàn giao v2](BAN-GIAO-V2.md) và [hướng dẫn v2](HUONG-DAN-V2.md) mô tả bản trước.
- Không kèm API key. Không cần dịch vụ AI để dựng từ kịch bản và tệp thu có sẵn.
