# Mây 2.5D Studio • v3.2 Preview

**Mốc ổn định là v3.1.** Đang thử tạo hình từ ảnh. Chưa đủ điều kiện nghiệm thu v3.2. Không dùng dữ liệu tập dượt thay cho bộ độc lập. Hồ sơ cũ vẫn dùng được. Nên làm việc trên bản sao và tải sổ về máy sau mỗi lần duyệt.

## Dùng thử nhanh

Cần Python 3.12, Blender, FFmpeg và ffprobe. Đã thử trên Linux với Blender 4.3.2. Trên Windows giải nén vào thư mục riêng, mở Mo-May.cmd. Lần đầu cần cài được các gói Python. Trên Linux dùng bash Mo-May.sh. Không yêu cầu khóa AI hoặc gửi ảnh ra dịch vụ. Cách chạy thủ công trong môi trường Python riêng từ thư mục May25 như sau.

```sh
python -m pip install -r requirements-studio.txt
python may.py doctor
python may.py ui
```

1. Mở **Sổ nhân vật**. Điền tên người duyệt, lý do. Nạp projects/portrait/cast.json để xem hai vai mẫu hoặc điền tên và bấm **Tạo vai**.
2. Chọn vai. Nạp Vung.png hoặc Bap.png từ projects/portrait. Nếu có nhiều người, khai số người rồi kéo một khung ôm riêng một người. Chỉ dùng hình được phép. Điền nguồn và phạm vi. Đánh dấu xác nhận đúng người. Với quy trình tạo hình, đi thẳng tới mục 04. Nút gắn ảnh ở mục 02 chỉ thêm tư liệu cho hồ sơ chưa có tạo hình.
3. Ở mục 04 chọn một ảnh chính diện hoặc bổ sung 2–4 ảnh đơn của cùng vai. **Tạo bản nháp** phân tích ảnh đầu tiên, so màu và tỉ lệ trên các ảnh phụ. Chọn chế độ chỉ đầu khi thiếu thân. Hình nghiêng, tóc che mắt hoặc nền rối có thể cần mặt nạ thủ công. Bộ kiểm tra góc, nét, ánh sáng và vùng che dùng đặc trưng ảnh đơn giản. Phải nhìn lại kết quả trước khi duyệt.
4. Chọn mốc rồi chạm trên ảnh. Cọ giữ và xóa sửa mặt nạ. Bấm **Cập nhật xem trước**. Có thể chỉnh tỉ lệ size, màu và mốc dưới dạng JSON. Thay đầu hoặc thân bằng PNG trong mục thay lớp rồi tạo lại bản nháp. Lớp đầu cần để trống mắt và miệng cho rig. Một số mốc chỉ thay đổi đường cắt PNG, chưa thay đổi xương trong Blender.
5. Tải ZIP gồm mask.png, draft.json, 16 lớp PNG, hình đầu, thân nếu có, và bảng so sánh 6 biểu cảm. Mốc tính theo tỉ lệ trong khung box của chủ thể, theo trái phải trên ảnh. Hình phân tích được thu nhỏ tối đa 1600 px mỗi chiều. Mặt nạ nhập lại phải cùng kích thước với mask.png. Mỗi ảnh đầu vào tối đa 8 MB và 16 triệu điểm ảnh. Giới hạn toàn bộ yêu cầu HTTP là 48 MB, gồm lịch sử và ảnh mã hóa.
6. Đánh dấu xác nhận ở mục 02 và 04, sau đó **Duyệt và lưu phiên bản mới**. Duyệt thay bộ ảnh trong bản mới. Sổ có cả ảnh gốc, mặt nạ và lớp dùng để dựng. Lưu sổ ở mục 03 trước khi đóng. Có thể khôi phục bản cũ thành phiên bản mới. Để dùng trong phim, chọn ghim và tải **Danh sách đã chọn**, sau đó nhập danh sách vào phần hồ sơ xuyên tập của trình dựng. Định dạng v3.0 chỉ giữ các thông tin tương thích.
7. Phim mẫu có phụ đề, nhạc và hiệu ứng. Mở projects/portrait/Vung-sheet.png và Bap-sheet.png để đối chiếu. Bản dựng dùng đầu và thân theo ảnh đã duyệt, tay chân từ rig có sẵn, mắt và miệng riêng. Khi đổi biến thể trang phục, thân trở về mẫu trang phục đã chọn. Bộ tách lớp dùng hình học và màu, chưa tái tạo đủ góc hoặc cơ thể bị che.

## Dựng lại và kiểm tra

```sh
python qa/portrait_demo.py
python -m studio.portrait projects/portrait/Vung.png --out Vung-layers.zip
python qa/gate.py v3.2-preview projects/portrait/smoke.json
python qa/fixtures32.py build/fixtures
python qa/bench32.py build/fixtures build/ballots
python qa/check_ballots.py build/ballots
```

Các bài giao diện mô phỏng cần Node.js. Lệnh đầu tái sử dụng sổ và phim mẫu. Video và film.blend nằm trong thư mục build được in ra. Dùng tên mới cho tệp lớp và thư mục phiếu. Nhật ký ở qa/releases/v3.1 và qa/releases/v3.2. Tiêu chí gốc và lộ trình còn lại nằm ở qa/releases/v3.2/plan. Các đường dẫn tương đối trong tài liệu gốc thuộc bộ bàn giao v3.0.

## Tạo bộ nghiệm thu riêng

Đọc [bước kiểm tra nguồn và khóa bộ độc lập](HUONG-DAN-LOI-DAN.md) trước khi đo. Xem qa/PHIEU-CHAM.txt và gói phiếu. Tạo thư mục holdout với 20 thư mục role01 tới role20. Mỗi thư mục chứa view0.png, view1.png, view2.png và ba tệp view0-mask.png, view1-mask.png, view2-mask.png. Dùng ảnh một người đã được cấp quyền, nền không có dấu gợi ý, cạnh dài tối đa 1600 px. view1 là chính diện để sinh bản tự động. Mặt nạ phải cùng kích thước ảnh, trắng 255 trên chủ thể, đen 0 ngoài nền. Có công cụ vẽ độc lập qa/ve-mat-na.html.

Sao chép groups.example.json từ gói phiếu thành holdout/groups.json và sửa đúng nhãn photo hoặc illustration của từng vai. Cần tối thiểu 5 vai mỗi nhóm để đủ lựa chọn cùng loại. Chọn nhân vật đồng phong cách trong mỗi nhóm. Đối chiếu quyền dùng và biên bản nguồn trước khi chạy. Không dùng lại vai hoặc tư liệu tinh chỉnh để nghiệm thu.

```sh
python qa/holdout32.py holdout --freeze
python qa/bench32.py holdout build/before
python qa/bench32.py holdout build/after edits
```

Lượt sau cần 20 ảnh đầu đã sửa trên nền trong suốt từ edits/role01.png đến edits/role20.png, cùng tệp edits/seconds.json ánh xạ role01 đến role20 sang số giây chỉnh thực tế. Giữ cùng khung hình và biểu cảm trung tính. Hai lượt dùng hai bộ khóa riêng. Chỉ phát một HTML cho mỗi người. Đọc điểm trong công cụ tổng hợp ngoại tuyến ở Quan-tri/tong-hop.html hoặc dùng cham.py. Không bỏ các ca lỗi. Bản đo tự động có lỗi tách hình tính 0, dữ liệu thiếu hoặc sai định dạng phải bổ sung và chạy lại. Việc đổi nhãn hay đạt điểm số không tự phê duyệt mốc.
