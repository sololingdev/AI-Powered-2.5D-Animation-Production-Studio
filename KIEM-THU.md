# Phạm vi kiểm thử Mây 1.0

Môi trường thực thi dùng Linux CPU, Python 3.12.16, Blender 4.3.2, FFmpeg 7.1.6, Pillow 13.0.0, NumPy 2.3.5.

| Nội dung | Kết quả |
|---|---|
| Phim dọc Trăng trốn ở đâu? | 8 cảnh, 240 khung Blender, 540 × 960 nguyên bản, 480 khung MP4 30 fps, 16,000 giây. Đã nghe âm thanh và xem khung mẫu cả 8 cảnh |
| Thử cảm xúc | 18 cảnh, 3 nhân vật lần lượt xuất hiện, 432 × 432, 12 fps, 18 giây. Kiểm tra 18 ảnh và nghe bản trộn |
| Kịch bản TXT | 4 cảnh tự động, toàn bộ quy trình tới MP4 288 × 512, 9,47 giây |
| Khôi phục | Bỏ thử frame 15 của phim TXT. Lần chạy kế tiếp chỉ render lại 1 ảnh, so sánh pixel không thấy chênh lệch |
| Dựng kiểu cũ | classic-preview tạo thành công 20 ảnh ở mức draft. Chưa render hết classic bằng bộ lệnh mới |
| Bộ xử lý tác vụ giao diện | Gọi trực tiếp hàm dựng phim từ một câu, tạo video ngang 512 × 288, ảnh bìa, storyboard, .blend và SRT |
| Bộ kiểm thử | 12 bài đạt, gồm đọc kịch bản, mốc nhịp, danh mục, chuyển cảnh, dữ liệu không hợp lệ, mã cache, khẩu hình, hạ nhạc, phản hồi AI mô phỏng và điều phối giao diện |
| Phát lại | FFmpeg giải mã trọn vẹn hai MP4 mẫu, ffprobe xác nhận tệp có H.264 và AAC cùng thời lượng |

## Những điều còn cần xác minh

- Đã kiểm tra cú pháp JavaScript và chạy hàm xử lý tác vụ. Không kiểm thử được thao tác trên trang thật vì trình duyệt ở môi trường riêng không truy cập máy chủ local. Chưa chạy trên Windows, Blender 5.x hoặc kiểm thử Full HD.
- AI ngoài chỉ thử bằng dữ liệu giả lập. Chưa dùng khóa thật của Fish Audio hay endpoint mô hình ngôn ngữ. Bộ demo không sử dụng giọng nói. Kiểm thử khẩu hình dùng mốc nhân tạo và tín hiệu kiểm thử. Chất lượng khớp phát âm thực phụ thuộc dữ liệu đầu vào.
- Kịch bản dài nên chia thành nhiều tập ngắn. Quá trình tạo file Blender ghi keyframe cho từng khung, tăng dung lượng khi có nhiều cảnh và bong bóng. Chọn preview trước, nhất là khi thay khung hình hoặc đổi tỉ lệ nhân vật.
- Các nút chỉnh cảnh thay dữ liệu JSON. Xem cảnh cập nhật cần chạy Dựng ảnh thử. Hình nhỏ trong giao diện chỉ thể hiện cảm xúc. Giao diện chỉ dùng âm thanh mặc định, tùy biến file riêng qua CLI.
