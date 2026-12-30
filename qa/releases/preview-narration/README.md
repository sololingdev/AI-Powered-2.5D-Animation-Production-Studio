# Kết quả kiểm tra · v3.2 Preview có lời dẫn

**Trạng thái phát hành vẫn là BLOCKED.** Nhánh thử nghiệm bổ sung lời dẫn trên gói v3.2 Preview đã nhận. Không gắn tag v3.2 hay thay đổi điều kiện sang v3.3. Chưa có bộ ảnh độc lập, người duyệt mặt nạ, điểm của ba người thật hay thời gian chỉnh thủ công.

| Phạm vi | Kết quả và bằng chứng |
|---|---|
| Mốc ban đầu | 89 bài đạt. Xem base-tests.log. |
| Hồi quy sau thay đổi | 103 bài đạt, gồm 11 bài lời dẫn và 3 bài hồ sơ bộ ảnh. Lượt đầu có 1 lỗi thứ tự thông báo sai giọng. Đã sửa và chạy lại, giữ gate-first.log và gate.log. |
| Giao diện | Gọi máy chủ HTTP cục bộ thật, kiểm tra JavaScript bằng mô phỏng DOM. Kiểm tra lưu bản riêng, gỡ lỗi thiếu câu, chọn vai và nhãn, kiểm soát tệp. Môi trường thiếu chương trình Chromium thực thi. Chưa xác minh bằng trình duyệt thật hoặc Windows. |
| Dựng phim | Blender 4.3.2 trên Linux, FFmpeg 7.1.6. Kiểm tra xương, tâm khuôn mặt, khóa hồ sơ và vật liệu nhúng trong dubcheck.log. 333 khung gốc, 15 fps, 960 × 540. MP4 H.264, 666 khung 30 fps bằng cách lặp đôi, AAC 22,2 giây. |
| Âm thanh | Một giọng Việt tổng hợp cho người dẫn ở cảnh 1 và 8. Sáu câu Vừng và Bắp giữ phụ đề. Không nhép theo người kể. Bản đọc còn hơi gượng ở “hai bạn nhỏ” và “dẫn cả hai”. Tệp WAV thay được. Không có đối thoại chồng giọng hoặc kiểm chứng nhận dạng bằng âm học. |
| Tạo hình | 60 tranh, trung vị IoU 0,975429, P10 0,914603. Đủ cảnh báo trên 20 ca khó. Kiểm tra cấu trúc phiếu gốc và phiếu tạo lại, không tính thành điểm người thật. Xem practice.json và checktest.log. |

## Quy trình dựng

Đã dựng bằng Cycles từ dự án gốc và kiểm tra bảng phân cảnh. Điều chỉnh tay ở cảnh 6, 7 rồi dựng lại hai cảnh. Ghép hai bản thu vào cảnh 1 và 8. Bản phối cuối dùng lại khung Blender khi hồ sơ, khung giờ, khẩu hình, góc máy và thiết lập hình khớp. Các cảnh có lời dẫn không có khẩu hình, các cảnh còn lại không có bản thu. Kiểm tra lại từng PNG và giải mã toàn bộ MP4. Xem assembled.log.

## Chạy lại trên bản sao

Từ thư mục May25, chạy các lệnh dưới đây. Cần có Node.js cho bước giao diện. Mã bài thử dùng tín hiệu đo thời gian tạm thời, không đưa tín hiệu đo vào phim.

```sh
python qa/gate.py preview-narration projects/portrait/smoke.json
python qa/narration_demo.py
python may.py render projects/narration/dub/film.json --quality demo
python qa/fixtures32.py build/fixtures
python qa/bench32.py build/fixtures build/ballots
python qa/check_ballots.py build/ballots
```

Hướng dẫn dùng bộ độc lập và giới hạn kiểm tra tự động có trong HUONG-DAN-LOI-DAN.md. Hồ sơ được kiểm tra bằng ca đơn vị. Chưa chạy trọn quy trình trên dữ liệu độc lập.
