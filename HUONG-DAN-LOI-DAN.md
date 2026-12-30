# Mây 2.5D Studio · Lời dẫn ngoài hình

Bản thử trên nền v3.2 Preview. Tệp gốc của Vừng và Bắp nằm trong `projects/portrait`. Mọi thay đổi dành cho phim mới nằm trong `projects/narration`. Mốc ổn định vẫn là v3.1. Xem thêm [kết quả đo](qa/releases/preview-narration/README.md).

## Xem phim trước

Mở `samples/preview-narration/video.mp4`. Phim có 8 cảnh, 22,2 giây. Hai câu đầu và cuối do người dẫn đọc. Sáu lượt của Vừng và Bắp dùng phụ đề, nhạc và hiệu ứng. Giọng nữ tổng hợp đang ở mức nghe thử. Nghe kỹ “hai bạn nhỏ” và “dẫn cả hai” trước khi dùng công khai.

| Cảnh | Trên hình | Lời dẫn | Tệp thu trong projects/narration |
| --- | --- | --- | --- |
| 01 · 0,00 giây | Vừng cầm đèn | Đêm hội đèn, có hai bạn nhỏ bị lạc. | dan-01.wav |
| 08 · 18,93 giây | Vừng và Bắp | Và ánh sao dẫn cả hai về nhà. | dan-08.wav |

Mở `film.blend` cạnh video để sửa chuyển động và tạo hình. Blender chứa các lớp hình đã đóng gói. Phụ đề và âm thanh được ghép sau bằng Python và FFmpeg. Xem MP4 để kiểm tra bản phối cuối. Tệp `mix.wav` trong cùng thư mục dùng khi cần đưa âm thanh vào trình dựng khác.

## Thử trên Windows

1. Giải nén cả gói vào thư mục mới. Chạy `May25/Mo-May.cmd` sau khi cài Python 3.12, Blender 4.3.2 và FFmpeg có ffprobe. Xem [hướng dẫn cài đặt](HUONG-DAN-32.md).
2. Nạp **projects/narration/film.json** bằng chức năng mở JSON. Đây là bản trước khi ghép tiếng. Lưu dự án nếu muốn giữ riêng bản đang biên tập.
3. Chọn cảnh. Trong **Lời dẫn và bản thu**, chọn **Người dẫn truyện • ngoài hình** hoặc một nhân vật trong cảnh. Người dẫn có nhãn phụ đề và mã giọng riêng cho cả phim. Bật hiển thị tên người nói để hiện nhãn.
4. Mở **Ghép bản thu theo cảnh**. Chọn hai WAV theo bảng. Có thể nghe riêng mỗi tệp. Để tùy chọn **Dùng phụ đề cho câu chưa có bản thu** bật khi chưa thu lời Vừng và Bắp. Tắt tùy chọn để yêu cầu thu đủ mọi câu có chữ chưa đánh dấu im lặng.
5. Chọn **Tạo bản có tiếng**. Ứng dụng lưu thêm một dự án có đuôi “Bản thu”. Nếu muốn thay một câu, mở lại bản trước khi ghép và chọn lại các tệp cần dùng. Đổi nội dung, thứ tự hay độ dài cảnh sau khi ghép cần căn lại từ bản chưa ghép. Lưu JSON riêng lẻ không sao chép WAV.
6. Chọn chất lượng và dựng phim. Nếu muốn dùng bản phối sẵn có, mở bản chưa ghép rồi chọn **Nhập Giọng đọc** với `projects/narration/dub/dialogue.wav`. Dùng đúng thời lượng và thứ tự của bản mẫu.

## Viết kịch bản

Dùng chế độ **Đạo diễn hội thoại offline** hoặc nhập nhiều tập. Tên trong ngoặc vuông chỉ vai đang diễn. Người dẫn không chiếm chỗ trong sổ nhân vật, không tạo xương và không điều khiển miệng của diễn viên. Ghi rõ vai ở đầu mỗi tập, sau khi đổi bối cảnh và ở mỗi câu dẫn nếu tự chia tập theo số câu.

```text
## Tập 1 – Ánh đèn
# Hội đèn
Lời dẫn: [Mây] Đêm xuống, Mây đếm từng chiếc đèn.
Linh: Cậu quên chiếc đèn trong tay rồi!
Lời dẫn: [Linh] Linh bật cười.
```

Các nhãn khác gồm Dẫn, Người dẫn truyện, Người kể chuyện và Narrator. Nếu sổ đã có nhân vật trùng nhãn, tên vai trong sổ được ưu tiên. Mỗi cảnh có một người nói. Kịch bản dài được chia thành nhiều cảnh. Kiểm tra số cảnh sau khi tách rồi mới nhập tệp. Chế độ tách câu đơn giản cũ không xử lý nhãn đặc biệt này.

## Chạy từ thư mục May25

Dựng lại với bản thu đã ghép sẵn bằng lệnh đầu. Hai lệnh sau dành cho lúc đổi tệp thu. Sao chép dữ liệu mẫu vào nơi làm việc riêng trước khi sửa.

```sh
python may.py render projects/narration/dub/film.json --quality demo
python -m studio.dialogue projects/narration/film.json projects/narration/cues.json build/loi-dan --allow-silent
python may.py render build/loi-dan/film.json --quality demo
```

Mỗi mục lời dẫn trong `cues.json` cần số cảnh từ 1, `actor` là `@narrator`, `voice` khớp hồ sơ, `text` đúng nguyên câu và `file` nằm trong thư mục chứa tệp chỉ dẫn. Lỗi đối chiếu dừng trước khi ghép. Mỗi tệp tối đa 59,9 giây. Giao diện nhận WAV, MP3, M4A, FLAC, OGG, tối đa 28 MB mỗi tệp và 30 MB tổng dung lượng âm thanh đầu vào. Cảnh dài thêm khi cần. Thời lượng thật và nguồn mỗi câu có trong `dub/dialogue.json`.

Mã `narrator` là nhãn nội bộ của các WAV mẫu. Giọng riêng lưu trong Sound. Studio chạy được ngoại tuyến với bản thu có sẵn. Tạo câu mới bằng giọng đã lưu cần truy cập đúng không gian Sound. Phần mềm không tự đăng nhập hoặc gọi dịch vụ này. Nếu dùng nhà cung cấp TTS riêng qua CLI, cấu hình mã do nhà cung cấp đó cấp trong `narrator.voice` và chỉ dùng `--tts` khi đồng ý gửi nội dung. Không đặt khóa API vào mã giọng.

## Kiểm tra bộ ảnh độc lập

Giữ bộ tập dượt riêng. Với bộ mới, sao chép `qa/holdout-template/nguon-anh.csv` và `groups.example.json` vào thư mục `holdout`. Đổi tên tệp thứ hai thành `groups.json`. Điền đủ nguồn, quyền dùng, ngày hết hạn lưu YYYY-MM-DD, mã người tô và người soát khác nhau cho 60 ảnh. Tạo ảnh và mặt nạ theo [hướng dẫn v3.2](HUONG-DAN-32.md). Sau khi duyệt dữ liệu, khóa một lần và chạy kiểm tra.

```sh
python qa/holdout32.py holdout --freeze
python qa/holdout32.py holdout
python qa/bench32.py holdout build/before
python qa/check_ballots.py build/before
python qa/bench32.py holdout build/after edits
```

Máy kiểm tra sự nhất quán của hồ sơ, ảnh, mặt nạ và nhãn nhóm. Máy phát hiện trùng khớp điểm ảnh với bộ tập dượt và hai ảnh phim mẫu. Người phụ trách vẫn cần xác minh quyền sử dụng, nguồn ảnh, biến thể ảnh và tính độc lập của người chấm. So mã dataset ở hai lượt. Giữ biên bản phân công riêng. Không kèm ảnh độc lập vào bản bàn giao. Dữ liệu thay đổi cần một thư mục và lượt đo mới.
