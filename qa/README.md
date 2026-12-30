# Cổng kiểm thử theo phiên bản

Mỗi mốc được commit/tag riêng sau khi kiểm thử thành công. Các log/JSON trong thư mục này ghi lại cổng đã chạy. Môi trường: Linux, Python 3.12.16, Blender 4.3.2 CPU, FFmpeg 7.1.6. `qa/v2.0.log` là lần chạy cuối 32/32; `*-preliminary.log` lưu lần trước khi bổ sung xác minh media.

| Mốc | Unittest tích lũy | Render thật | Kết quả |
|---|---:|---|---|
| 1.1 | 15/15 | 5 frame, xóa/khôi phục 1 frame, so pixel | PASS |
| 1.2 | 16/16 | 5 frame, HTTP + JS mock DOM | PASS |
| 1.3 | 19/19 | 12 frame, 2 vai/2 cảnh | PASS |
| 1.4 | 22/22 | 29 frame, 6 cảnh/6 đạo cụ; sửa lỗi nội suy và kiểm tra trạng thái Blender | PASS |
| 1.5 | 26/26 | 60 frame → 120 frame MP4, chuyển động + mốc khẩu hình | PASS |
| 1.6 | 29/29 | 90 frame → 180 MP4, 4 cảnh hội thoại | PASS |
| 2.0 | 32/32 | 90 frame → 180 MP4, hàng đợi 3 tập, sửa lỗi tệp xuất | PASS |

## Kiểm thử cuối bổ sung

- Hàng đợi thực: xuất 3 tập, chạy lại bỏ qua 3; phá MP4 tập 2 → chỉ xuất lại tập 2; phá JSON khẩu hình tập 3 → chỉ xuất lại tập 3. Giải mã MP4 thành công, receipt SHA-256 và media được kiểm tra.
- Tái dựng demo v1.0: 8 cảnh, 240 khung Blender, 480 khung H.264/AAC 30 FPS 288×512, đúng 16 giây. So sánh 8 ảnh giữa cảnh từ mã v1.0 và v2.0 tại cùng chất lượng Draft: giống 100% pixel ở cả 8 ảnh. Không suy rộng kết quả này thành mọi khung/cấu hình.
- Preview HD: 1280×720, 4 cảnh. Video demo Preview: 768×432, 30 FPS 6 giây, giải mã đầy đủ. Các tệp thực tế nằm trong samples/v2.0.
- API HTTP đã chạy thực: lưu/mở/list, nhập media, token sai bị từ chối, tạo hàng đợi. Javascript editor chạy trong môi trường DOM mô phỏng: thêm cảnh, timeline, undo/redo, lưu/mở, tạo vai, thêm nhân vật/đạo cụ, mở hàng đợi.
- Browser Chromium hệ thống thiếu binary nên chưa kiểm tra thao tác trình duyệt thật; không đánh dấu đạt phần UI E2E Chromium. Chưa thử Windows, Blender 5.x, render Full HD cả phim, endpoint AI thật hoặc giọng đọc thật.

## Cách chạy lại

```bash
python -m unittest discover -s tests -v
python qa/gate.py v2.0 projects/dialogue/film.json
python qa/production_e2e.py
python qa/editor_http.py
```

Các file log có đường dẫn máy kiểm thử, chỉ để làm bằng chứng; khi chạy trên máy bạn đường dẫn sẽ khác.
