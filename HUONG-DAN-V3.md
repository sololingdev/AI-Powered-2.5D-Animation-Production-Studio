# Hướng dẫn sản xuất v3.0

## Từ một kịch bản đến nhiều tập

Dùng `## Tập 1 – Tên` để mở mỗi tập. Dùng `# Rừng đêm`, `# Hội đèn`, `# Bãi biển`, `# Rừng`, `# Lớp học`, `# Quán cà phê`, `# Vũ trụ`, `# Xưởng`, `# Sân thượng`, `# Phòng sách` hoặc `# Dưới nước` để đổi bối cảnh. Viết mỗi lượt thoại trên một dòng, ví dụ `Linh: [gật đầu] Đừng lo, có tớ đây.` Chỉ dẫn trong ngoặc vuông được phân tích và bỏ khỏi phụ đề. Không có tên vai thì gán cho Mây.

```sh
python -m studio.series --input projects/star/story.txt --title "Thử tự động" --out build/auto --produce --quality draft
python may.py series build/auto/series.json --quality draft --out build/auto/videos
```

Nếu không có tiêu đề tập, phần mềm chia theo câu, cắt tiếp mỗi 12 từ và gom 10 đoạn mỗi tập. Dùng `--limit 6` để thay đổi. Định dạng nhận gồm TXT, Markdown, DOCX và PDF có lớp chữ. Tối đa 100 tập bằng dòng lệnh, 30 qua giao diện và 12 vai mỗi kịch bản. Chức năng phân vai tự động hiển thị tối đa hai người cùng lúc. Khi chỉnh tay có thể thêm ba bạn diễn.

Bỏ `--produce` để chỉ tạo kế hoạch. Kiểm tra `metadata.json` từng tập, gồm mô tả, bối cảnh, vai, thời lượng và cảnh cần xem lại. Hệ thống kéo dài cảnh có chữ quá nhanh, ngăn một số bước đi cắt qua bạn diễn, cảnh báo che nhau và kiểm tra kích cỡ phụ đề. Dùng lệnh thứ hai sau khi sửa từng film.json. Hàng đợi bỏ qua kết quả còn đúng mã kiểm tra. Khi đổi phiên bản mã, nội dung hay tài nguyên thì có thể cần dựng lại. Giữ thư mục build để có thể tận dụng lại khung hình cũ.

## Giữ nhất quán Character Registry

1. Thiết lập ngoại hình trong trình sửa, điền tên, danh sách bí danh, mã giọng và nét tính cách rồi khóa hồ sơ. Lưu JSON tải xuống thành bản gốc của loạt phim. Có thể dùng bản mẫu `projects/star/registry.json`. Các trường traits được lưu để đối chiếu, chưa tự điều khiển toàn bộ cách diễn.
2. Nạp lại JSON cho những lần tạo phim tiếp theo. Dòng lệnh dùng `--registry projects/star/registry.json`. Tên khác hoa thường, dạng dấu Unicode hay khoảng trắng được quy về cùng vai. Không tự bỏ dấu tiếng Việt. Muốn chấp nhận “May” cho “Mây”, thêm vào aliases. Danh sách cố định chặn vai lạ.
3. ID main và Role2 giữ tương thích với Mây và Linh. Những tên mới có ID xác định từ tên chuẩn hóa. Khi không cấp hồ sơ, hãy giữ bản registry.json sinh ra ở đầu ra để sử dụng tiếp. Tránh tự đổi ID giữa các tập.
4. Khóa mỗi vai bao gồm ID, thông tin nhận dạng, màu đã tính, tóc, mặt, tỉ lệ, trang phục, kiểu thân, phụ kiện, dáng và giọng. Loạt tạo bằng dòng lệnh ghi thêm dấu kiểm tra của toàn bộ Registry vào series.json. Nếu một tập thiếu hồ sơ hoặc bị thay đổi, hàng đợi dừng trước khi dựng. Muốn thay đổi thiết kế có chủ đích, lập bản Registry mới và tái tạo các tập liên quan ở thư mục khác. Đây là kiểm tra tính nhất quán dữ liệu, không chứng thực nguồn gốc.
5. Tệp v2 cũ chưa có identities vẫn mở được. Cần gán hồ sơ trước khi dựa vào kiểm tra nhận dạng. Hàng đợi dự án lưu thủ công so khớp các vai đã có khóa, không thể suy ra hồ sơ bị thiếu ở dự án cũ. Muốn ghim toàn bộ danh sách, dùng quy trình dòng lệnh ở trên.

## Diễn xuất, bối cảnh và tham chiếu

- Mở `assets/gallery/May25-v3.png` để xem 48 trạng thái. Phân tích câu tiếng Việt dùng quy tắc, một số cách phủ định và trạng thái trước. Hãy kiểm tra câu mỉa mai, đại từ, từ đồng nghĩa và những chỉ dẫn trái ngược. Có thể ghi đè từng cảnh bằng `beats`. Mốc `at` tăng từ 0 đến 1. Xem `projects/star/directions.json` làm mẫu.
- 30 biến thể mặt, 60 tóc, 80 trang phục, 100 phụ kiện và 15 tỉ lệ thân mới là tổ hợp tham số. Mười kiểu diện mạo dùng chung hệ xương. Tạo hình thú, người máy vẫn dùng chuyển động hai chân. `actions` chạy nối tiếp, `reach_target` điều khiển tay trong mặt phẳng. Đạo cụ `held_by` theo tay trái hoặc phải. `flight` là bộ ba đích ngang, cao, độ vồng.
- 11 bối cảnh và 9 đạo cụ. Có thể đặt cỡ cảnh, chuyển động, khẩu độ, sắc sáng và ánh sáng môi trường. `insert` tập trung đạo cụ tự do đầu tiên. `reaction` ưu tiên bạn diễn đầu tiên. Xem thử trước khi xuất chính thức, nhất là với phim dọc.
- Ảnh tham chiếu cho phép lấy màu, độ ấm hoặc dùng làm nền. Video được lấy 4 mẫu/giây trong tối đa 60 giây đầu để ước lượng cắt cảnh và mức chuyển động. Câu lệnh `python may.py reference anh.jpg --out build/ref.json` ghi kết quả ra tệp mới. Thêm `--vision ten_api` khi muốn gửi ảnh thu nhỏ tới dịch vụ có hỗ trợ ảnh. Chưa có tái dựng khuôn mặt, sao chép chuyển động xương từ video hay OCR.

## Âm thanh theo vai

Trong directions, cues đánh số từ 1 theo cảnh. Mỗi bản thu có `file` tương đối trong thư mục chứa chỉ dẫn, `voice` khớp Registry và có thể thêm `actor`, `text` để đối chiếu. Sai vai, câu hoặc giọng sẽ dừng. Một cảnh có một người nói. Khi khai báo bản thu, thiếu câu sẽ báo lỗi trừ khi chọn `--allow-silent` hoặc đánh dấu silent. Hệ thống xếp theo khung hình, tăng thời lượng để không cắt lời, giảm nền khi có tiếng nói. Xác minh metadata không xác minh danh tính giọng bằng âm học.

```sh
python -m studio.dialogue film.json cues.json build/dub --allow-silent
python may.py render build/dub/film.json --quality preview
```

Phim đã có đường voice, words hoặc phonemes cần được tách khỏi bản dựng trước khi ghép từ đầu. Có thể gắn mốc từ và khẩu hình sau khi ghép. Ưu tiên khẩu hình thủ công, sau đó mốc từ, cuối cùng biên độ. Demo dùng biên độ. Chưa có nhận dạng âm vị tiếng Việt tự động.

## API và MCP

Giao diện nhận JSON, cURL có thân JSON hoặc OpenAPI JSON có đúng một POST tĩnh. Chỉ đọc cấu hình cần thiết, không chạy lệnh shell. Dùng biến môi trường trên máy cho thông tin xác thực. Chỉ kết nối dịch vụ tin cậy. Cấu hình nằm ở providers.local.json, được loại khỏi Git. Tên API ví dụ là writer.

```json
{"url":"http://127.0.0.1:8000/v1/chat/completions","model":"local","mode":"chat","key_env":"MAY_AI_KEY"}
```

```sh
python -m studio.series --topic "Hai người bạn tìm một ngôi sao" --providers writer --out build/ai --produce --quality draft
python -m studio.bridge list
python -m studio.bridge
```

API chat phải trả choices[0].message.content. Có thể đặt nhiều tên theo thứ tự dự phòng. Chế độ tts dùng POST với model, voice, input và response_format, nhận dữ liệu âm thanh. Chỉ dùng `--tts ten_api` khi đã cấu hình đúng mã giọng và đồng ý gửi lời thoại. Chế độ json nhận payload trực tiếp. Không hỗ trợ mọi loại xác thực, streaming hoặc endpoint tùy ý.

Lệnh cuối chạy máy chủ MCP stdio, dùng Python của môi trường ảo, thư mục làm việc là May25. Có các công cụ analyze_script, analyze_emotion, create_character, check_quality, render_episode, render_series. Chỉ tên cấu hình có trong biến MAY_MCP_TOOLS phân cách dấu phẩy mới thành công cụ api_ tương ứng, trừ TTS. Client có thể gọi máy chủ stdio khác bằng `python -m studio.bridge list "{}" server.json`. Chỉ dùng server.json tin cậy vì đó là lệnh chạy chương trình và danh sách tham số. Không chia sẻ máy chủ cục bộ công khai.
