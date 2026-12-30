# Mây 2.5D Studio • Nghiệm thu v3.0

Nguồn là nhánh studio3, kế thừa commit 583e784 của v2.0. Mỗi mốc có một tag riêng. Script qa/checkpoint.sh đối chiếu tag tiền nhiệm, chạy kiểm tra tích lũy, mở tệp Blender và giải mã MP4. Chỉ tạo tag khi các bước thành công. Log thành công trong qa/v3, tóm tắt từng mốc tại qa/v2.x.json và qa/v3.0.json. Số bài là số ca kiểm thử tự động tích lũy, không phải số tính năng hoặc phần trăm chính xác.

| Mốc | Số ca | Phạm vi kiểm tra chính |
|---|---:|---|
| v2.1 | 36 | Khóa hồ sơ, bí danh, 24 hoán vị của 4 vai, phát hiện đổi giọng |
| v2.2 | 39 | Nhập cấu hình, HTTP vòng lặp cục bộ, MCP stdio |
| v2.3 | 41 | Đọc tham chiếu chữ, ảnh và video có sẵn |
| v2.4 | 44 | Biến thể tạo hình, hồ sơ cũ, khác biệt ảnh |
| v2.5 | 47 | Cảm xúc, phủ định, người nghe, mốc diễn xuất |
| v2.6 | 50 | Nối động tác, giải khớp tay, vật cầm |
| v2.7 | 52 | Bối cảnh đêm, đạo cụ, giới hạn thông số |
| v2.8 | 54 | Khung dọc, ngang, vuông, cận vật, góc nhìn người nghe |
| v2.9 | 57 | Xếp bản thu theo vai, đoạn thiếu tiếng, thời lượng |
| v3.0 | 71 | Chuỗi tập, kiểm tra xuyên tập, 48 câu mẫu, HTTP TTS mô phỏng, nhãn thoại, đường bay |

## Kết quả bổ sung

- **Demo hai tập** dùng bản thảo, Registry và tệp chỉ dẫn riêng. 9 cảnh, 383 khung Blender ở 15 hình/giây. MP4 ghép dài 25,53 giây, 960 × 540, H.264 30 hình/giây bằng cách lặp khung, AAC stereo. Tập 1 bắt đầu bằng Mây, tập 2 bằng Linh. Đối chiếu 6 ảnh bộ phận mỗi vai, 12 mã SHA-256 giống nhau giữa hai tập. Kiểm tra vật liệu, dữ liệu ảnh đã nhúng và khóa nhân vật trong Blender. Lần chạy tiếp bỏ qua cả 2 tập còn hợp lệ. Xem qa/v3/demo.json, demo.log và combined.json.
- **Thử không dùng chỉ dẫn** bằng một TXT bốn lượt thoại và giới hạn 2 đoạn mỗi tập. Dựng hai MP4 thật ở mức draft, làm hỏng bản sao MP4 tập 2, chạy lại. Tập 1 được bỏ qua, tập 2 được phục hồi từ khung đã dựng. Giải mã lại cả hai. Xem qa/v3/auto.json và auto.log.
- **Nhận dạng nhân vật** qua 30 tập dữ liệu xoay thứ tự 4 vai, không render đủ 30 tập. Thử thay tóc, trang phục, dáng, thân, phụ kiện, mặt, màu, tỉ lệ, giọng, hồ sơ bị xóa và vai viết sai tên. Đây là phép thử dữ liệu có kiểm soát.
- **Cảm xúc** có 48 câu được soạn theo từng trạng thái cùng các tình huống cụ thể như phủ định và kìm nén. Không dùng kết quả này để dự đoán tỉ lệ đúng trên kịch bản mới.
- **Giọng** dùng giọng Linh tổng hợp có sẵn trong dự án demo và phụ đề cho Mây. Đã thử cách phân luồng nhiều vai bằng tín hiệu kiểm tra và HTTP giả lập. Chưa đánh giá hai giọng nói tự nhiên phát đồng thời. Chưa thử dịch vụ AI bên ngoài bằng khóa thật.
- **Nền tảng** kiểm tra trên Linux với Blender 4.3.2, FFmpeg, Python và Node. Đã thử máy chủ giao diện qua HTTP, JavaScript với DOM mô phỏng và MCP stdio thật. Trình Chromium trong môi trường thiếu tệp thực thi. Chưa chạy tương tác trong trình duyệt thật, Windows hay macOS.

## Chạy lại

Từ thư mục May25 dùng môi trường đã cài requirements-studio.txt và có Node, Blender, FFmpeg, ffprobe.

```sh
python -m unittest discover -s tests -v
python qa/editor_http.py
python qa/auto.py
python qa/demo.py demo
```

Lệnh cuối tạo lại bản dựng ở build/star-demo. Các tệp qa/v3/demo.json và auto.json được cập nhật. Muốn chạy kiểm tra trình duyệt tùy chọn cần Playwright và Chromium hoạt động, chạy python qa/browser_optional.py. Không chạy checkpoint.sh trong ZIP vì script đó cần lịch sử Git và tạo commit.
