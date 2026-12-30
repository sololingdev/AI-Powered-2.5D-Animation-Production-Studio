# Mây 2.5D Studio v2.0 — Bàn giao

**Mốc gốc:** May25-Studio-v1.0. Mã legacy và các mẫu v1.0 được giữ lại. Không cần API để tạo/dựng phim thông thường. Đây là công cụ hoạt hình 2.5D, không phải trình sinh video tự do từ prompt.

## Chạy thử trên Windows

1. Giải nén thư mục May25, không chạy trực tiếp trong ZIP.
2. Cài Python 3.11/3.12, Blender 4.3.2, FFmpeg + ffprobe có trên PATH.
3. Mở **Mo-May.cmd**. Lần đầu cần mạng nếu chưa có Pillow/NumPy.
4. Nhập kịch bản, chọn Đạo diễn hội thoại offline, chọn cảnh, chỉnh nhân vật/bối cảnh/đạo cụ/hành động, lưu dự án, dựng ảnh thử, rồi xuất MP4.
5. Mở "Xuất nhiều tập" sau khi đã lưu các dự án. Chọn lần lượt theo thứ tự mong muốn. Cổng kiểm tra hash cho phép bỏ qua tập đã xuất hợp lệ khi chạy lại.
6. Linux/macOS: chạy `bash Mo-May.sh`, hoặc tạo venv theo README.

Xem `README.md` để biết các khóa JSON cũ; xem `HUONG-DAN-V2.md` để biết phần bổ sung. `KIEM-THU.md` chứa báo cáo v1.0. Báo cáo nâng cấp từng phiên bản nằm trong `qa/`. Các clip render thật của phiên bản mới đặt trong `samples/v2.0/`.

## Thận trọng

- Dựng bằng Cycles CPU có thể chậm. Dùng Draft trước.
- Editor là ứng dụng local, không mở editor.html trực tiếp. Không công khai server 127.0.0.1.
- Kiến trúc vẫn là rig 2D nhìn chính diện trong thế giới 3D; hoạt ảnh và đạo cụ theo danh mục, không thể dựng mọi đồ vật/ngữ cảnh.
- Chưa xác minh chạy trên Windows thực tế, Blender 5.x hoặc khả năng render cả phim Full HD. Kiểm thử JavaScript bằng DOM mô phỏng và API HTTP thật, không thay cho kiểm thử giao diện trên trình duyệt thật.
- AI trực tuyến và Fish Audio cần cấu hình riêng; chỉ thử phản hồi AI mô phỏng, chưa sử dụng API thực. Khẩu hình kiểm tra với mốc nhân tạo, chưa định lượng độ chính xác giọng tiếng Việt thật.
- Mã legacy chưa có giấy phép rõ ràng; xác nhận quyền trước khi phân phối/thương mại hóa.
