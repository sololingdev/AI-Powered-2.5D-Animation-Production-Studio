# v3.1 • PASS

Điểm gốc v3.0, nhánh roadmap-4. Python 3.12.16, Linux, Blender 4.3.2, FFmpeg 7.1.6. Mở /cast từ giao diện, chọn người duyệt rồi nạp sổ hoặc chọn Mây và Linh. Lưu bản có lịch sử để quay lại và xuất danh sách đã chọn cho kịch bản. Sổ chứa cả dữ liệu ảnh. Giữ tệp trong phạm vi đã khai báo. Việc xác nhận vùng có đúng một chủ thể do người dùng thực hiện.

- 3.1-01 • Đạt 30 tập, 4 vai, 3 bộ đồ mỗi vai, 24 hoán vị ở mức kế hoạch. Hai tập thật trong qa/wardrobe.py cho thấy đầu và giọng Mây giữ nguyên, thân đổi áo, tài nguyên Linh không đổi. Xem results.json và hai ảnh kèm theo.
- 3.1-02 • Đạt 20/20 ca xung đột. Không tự hợp nhất tên, bí danh, vùng ảnh trùng hay ảnh khai báo nhiều chủ thể chưa cắt.
- 3.1-03 • Chặn 40/40 lỗi trước khi tạo thư mục đầu ra. Đã thử khóa, nguồn ảnh, ID, bí danh, voice profile, rig, phiên bản, trình tạo, trang phục và thiếu hồ sơ. Tách biến thể khỏi ID, giữ lịch sử thay đổi. Hàm pinned đối chiếu độc lập với bản đã duyệt. Đọc mẫu ở ba tag cũ, kiểm tra chuyển đi và về hồ sơ v3.0. Hạ phiên bản chỉ xuất các trường cũ, giữ sổ mới để không mất lịch sử.
- Ban đầu MCP trả văn bản JSON dưới dạng danh sách. Đã chuẩn hóa kết quả verify_character, kiểm thử lại thành công. Giao diện HTTP và CLI dùng chung operations. JavaScript kiểm tra bằng Node và DOM mô phỏng. Chưa kiểm tra trình duyệt thật.
- Chạy python qa/wardrobe.py rồi python qa/gate.py v3.1 build/wardrobe/tap-02/film.json để đối chiếu. Kiểm tra lại 79 ca, cả hai .blend và giải mã MP4. Xem gate.log, wardrobe.log, legacy.json. Dùng tag v3.0 trên bản sao riêng để quay lại.
