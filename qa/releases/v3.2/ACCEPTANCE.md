# v3.2 Preview • BLOCKED

Dựa trên tag v3.1, commit 33075d4. Bản thử tiếp nối lịch sử v3.0. Không phát hành tag v3.2. Các mốc v3.3–v4.0 vẫn chờ. Xem tiêu chí gốc trong plan và phiếu hiện tại trong status.json.

## Phạm vi đã chạy

- 89 bài kiểm tra tích lũy, máy chủ cục bộ, JavaScript mô phỏng, đối chiếu giọng và lớp ảnh trong Blender, kiểm tra khung, đóng gói và giải mã MP4. Có cảnh báo thư viện Pydantic ở phần MCP. Không có lỗi trong bộ kiểm tra tự động. PASS trong qa/v3.2-preview.json chỉ là kết quả hồi quy kỹ thuật.
- 20 ca khó có chủ đích, mỗi nhóm 5 ca gồm nhiều nhân vật, ngược sáng, mất chân và che giữa hình. 20/20 có cảnh báo cần thiết. Chưa đo độ chính xác cảnh báo trên ảnh đời thực. Có cảnh báo che khuất nhầm trên tranh nền đơn. Khi bản nháp hoặc vai thay đổi, mã duyệt cũ không hợp lệ.
- 60 tranh do qa/fixtures32.py tạo, phân thành 20 vai. Mặt nạ chuẩn lấy từ độ phủ trước khi ghép nền. Đo mặt nạ trước chỉnh trên toàn bộ 60 ảnh, trung vị 0,975429, P10 0,914603, thấp nhất 0,879104. Chưa có số đo nhóm ảnh chụp. Bộ tranh này đã dùng để tinh chỉnh, chỉ dùng làm hồi quy.
- Ba phiếu, mỗi phiếu 20 câu. Đã kiểm tra mã JavaScript, chuyển câu, số ảnh, tổng hợp, ngưỡng điểm với số giả lập riêng và từ chối phiếu trùng hoặc thiếu. Không có điểm do người thật chấm. Trình khởi chạy Chromium trong môi trường thử thiếu chương trình thực thi, nên chưa xác minh kéo thả, mở phiếu và tải tệp trong trình duyệt thật.
- Phim Đường về của sao sử dụng hai vai ngoài 20 chỉ số thử, cùng bộ sinh hình. Vừng có tóc búi đôi xanh và kẹp nơ, Bắp có hoa, tóc tím và áo sọc. Dùng chỉ dẫn thủ công trong projects/portrait/film.json, 6 cảnh. Khung nguồn 15 fps, xuất 30 fps bằng lặp khung. Nhạc @moon và hiệu ứng từ bộ gốc. Chưa có bản thu lời. Ở bản dựng đầu, sao che mặt Bắp khoảng 6,85 giây. Đã đổi đường bay về giữa và kiểm tra lại. Một số động tác tay vẫn lướt qua mặt. Chưa đánh giá diễn xuất như v3.5.
- Bằng chứng gồm gate.log, demo.log, qa.json, captions.srt, keyframes.jpg, cases.json, iou.csv, metrics.json và ballot.log. Xem hai ảnh đầu vào và bảng vai trong projects/portrait. Lệnh chạy lại ở HUONG-DAN-32.md.

## Điều kiện tiếp tục

Đóng băng bộ mới có ảnh thật và tranh, mặt nạ duyệt độc lập. Đo IoU toàn bộ và báo riêng hai nhóm. Chấm đúng tối thiểu 54/60 trước sửa với 3 người thực sự độc lập. Ghi thời gian chỉnh, thuộc tính sai và điểm sau sửa riêng. Người phụ trách đối chiếu toàn bộ trước khi gắn tag. Phần mềm không phát hành tự động theo điểm phiếu.
