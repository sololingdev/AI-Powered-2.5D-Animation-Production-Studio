**May25 v3.3 Preview** • [Hướng dẫn và đánh giá](DANH-GIA-33.md) • [Mẫu](Mau-kich-ban.json)

Các bản trước
Bản hiện tại **v3.2 Preview** • [Bắt đầu](HUONG-DAN-32.md) • [Kiểm thử và giới hạn](qa/releases/v3.2/ACCEPTANCE.md)

> **Bản v3.0** — Bắt đầu tại [00-DOC-TRUOC.md](00-DOC-TRUOC.md). Các hướng dẫn bên dưới lưu lại cách dùng phiên bản cũ.

> **Mây Studio v2.0:** đọc [00-DOC-TRUOC.md](00-DOC-TRUOC.md) và [HUONG-DAN-V2.md](HUONG-DAN-V2.md) trước. Phần dưới giữ tài liệu gốc v1.0 để tương thích dữ liệu cũ.

# Mây 2.5D • Bản thử nghiệm 1.0

Mây chuyển kịch bản tiếng Việt thành phim hoạt hình bằng Python, Blender và FFmpeg. Có thể sửa từng cảnh trong giao diện cục bộ hoặc quản lý các dự án bằng JSON. Xem ngay phim và mở cảnh Blender mẫu trong thư mục `samples`. Tệp Blender chứa hình và chuyển động. Phụ đề, chuyển cảnh và âm thanh được ghép ở bước hậu kỳ.

## 1. Chạy trên Windows

1. Giải nén toàn bộ vào một thư mục có quyền ghi, ví dụ `D:\May25`. Không chạy trực tiếp trong ZIP.
2. Chuẩn bị Python 3.11 hoặc 3.12, Blender 4.3.2 và FFmpeg kèm ffprobe trên PATH. FFmpeg cần bộ mã hóa libx264 và AAC.
3. Nhấp đúp **Mo-May.cmd**. Lần đầu, chương trình tạo môi trường Python trong `.venv` và tải Pillow, NumPy từ kho pip. Cần mạng cho lần cài đầu tiên. Sau đó quy trình dựng cơ bản chạy ngoại tuyến.
4. Chọn **Nhập kịch bản** hoặc sửa phim mẫu. Mỗi câu ngắn ứng với một cảnh. Chỉnh cường độ, thời lượng, camera, đèn và nhạc. Nhấn **Lưu JSON** để giữ bản chỉnh sửa. Chọn **Dựng ảnh thử** trước khi **Xuất MP4**. Hãy giữ cửa sổ lệnh mở cho tới khi hoàn tất.
5. Cũng có thể kéo một file TXT UTF-8 hoặc JSON thả lên **Mo-May.cmd** để dựng thẳng MP4 chất lượng preview. Kết quả ở `build/<mã dự án>/`. Chạy lại cùng dự án, chất lượng và phiên bản mã để tiếp tục từ các PNG hợp lệ.

Nếu Blender ở chỗ khác, chỉ định đường dẫn trong PowerShell. Mở terminal tại thư mục chứa may.py.

```powershell
$env:BLENDER_BIN = 'D:\Blender\blender.exe'
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe may.py doctor
.\.venv\Scripts\python.exe may.py ui
```

Khi môi trường ảo đã kích hoạt, có thể dùng `python` như các ví dụ dưới. Trên Linux hoặc macOS dùng `python3 -m venv .venv` và `source .venv/bin/activate`. Cổng 127.0.0.1 được chọn tự động. Trang web chạy cùng máy, không mở trực tiếp editor.html.

## 2. Lệnh thường dùng

| Lệnh | Kết quả |
|---|---|
| `python may.py render projects/story.txt --quality draft` | Tự chia câu, chọn bối cảnh, biểu cảm, nhịp, ghép nhạc, phụ đề và MP4 |
| `python may.py plan projects/story.txt` | Tạo plan.json để sửa trước khi dựng |
| `python may.py preview projects/demo/film.json --quality demo` | Một ảnh giữa mỗi cảnh, bảng phân cảnh và bìa |
| `python may.py render projects/demo/film.json --quality demo` | Dựng bản Trăng trốn ở đâu? như mẫu |
| `python may.py build projects/emotions/film.json` | Xuất film.blend có 3 bộ nhân vật, 18 cảnh và ảnh nhúng |
| `python may.py render projects/emotions/film.json --quality preview` | Xuất video vuông thử mọi cảm xúc |
| `python may.py batch projects --quality draft --threads 4` | Dựng lần lượt các thư mục con có film.json |
| `python may.py classic-preview --quality draft` | Chạy tập 1 của repo cũ, xuất 20 ảnh thử |
| `python may.py classic --quality preview` | Dựng tập 1 cũ bằng EEVEE, thay nhạc và dùng hậu kỳ Mây |
| `python may.py gallery` | Tạo lại bảng biểu cảm và biểu tượng trong assets/gallery |
| `python -m unittest discover -s tests -v` | Chạy bộ kiểm thử |

Chất lượng theo cạnh ngắn là draft 288 px, preview 432 px, demo 540 px, hd 720 px, full 1080 px. Mặc định preview. Số mẫu Cycles lần lượt là 1, 2, 4, 6, 10. Ảnh thử và phim cùng cấu hình dùng chung cache. Đổi cảnh, âm thanh, chất lượng hoặc mã nguồn sẽ tạo cache mới. Hạn chế chạy đồng thời cùng một dự án vào cùng cache. Có thể xóa thư mục build sau khi đã sao lưu bản cần giữ. Nếu sửa thủ công film.blend, hãy sao chép sang chỗ khác và render từ Blender hoặc xóa các PNG cũ trong cache của bản đó.

## 3. Dữ liệu phim

Sao chép `projects/demo/film.json` sang thư mục mới rồi chỉnh sửa. Dùng dấu chấm cho số thập phân. Ví dụ tối thiểu sau chạy ngoại tuyến.

```json
{
  "title":"Một người bạn nhỏ",
  "fps":15, "bpm":120, "beat":true, "format":"9:16",
  "palette":"mint", "shape":"oval", "hair":"bun",
  "shots":[
    {"text":"Ai thổi bong bóng vậy?", "duration":2, "set":"reef", "fish":true, "emotion":"curious", "camera":"push", "cue":"bubble", "x":-0.25},
    {"text":"Thì ra là cậu!", "duration":2, "set":"reef", "fish":true, "emotion":"joy", "camera":"pull", "transition":"iris", "fade":0.35, "x":-0.25}
  ]
}
```

### Nhân vật

Mỗi cảnh chọn một người qua `actor` và có thể thêm Cá Nóc. Nhân vật mặc định là main. Khai báo nhân vật thay thế trong actors như ở projects/emotions. Các bộ phận gắn vào 10 xương Blender cho thân, đầu, cánh tay, khuỷu, chân và bàn chân. Mắt, miệng và dấu hiệu cảm xúc là các lớp thay thế riêng. Đây là rig cắt giấy nhìn chính diện. Xoay ngang quá rộng có thể làm mặt bị mỏng hoặc ra ngoài khung.

| Khóa | Các giá trị |
|---|---|
| palette | berry, mint, sun, lilac |
| colors | Danh sách 5 chuỗi #RRGGBB theo thứ tự áo, quần, điểm nhấn, da, tóc. Ghi đè palette |
| hair / shape | wave, bun, spike và round, square, oval |
| size / x | Chiều lớn 0.55–1.25 ở cấp nhân vật, dịch ngang từ −0.65 đến 0.65 ở cấp cảnh |
| emotion | joy, anger, love, disgust, sad, fear, wish, surprise, curious, focus, proud, shy, confused, sleepy, relief, play, calm, neutral |
| pose | down, cheer, fist, hug, guard, stop, open, think, point, hip, wave. Bỏ trường này để chọn theo cảm xúc |
| intensity | 0–2. Điều khiển mức nhún, vung tay, nghiêng đầu, dấu cảm xúc và tiếng động. Cảnh ghi đè thiết lập chung |

### Máy quay, màu sắc và dựng

| Khóa | Ý nghĩa và phạm vi |
|---|---|
| set | roof là sân thượng, studio là phòng sách, reef là thế giới dưới nước |
| fish / moon | true hoặc false để hiện đạo cụ |
| camera | push, pull, orbit, pan, tilt, roll, snap, still |
| easing | smooth, linear, in, out, back |
| zoom / move | 0.65–1.55 và biên độ di chuyển 0–2 |
| pitch / orbit / roll | Góc cao ±22°, quỹ đạo ±32°, độ nghiêng ±25° |
| shake | 0–1, rung giảm dần đầu cảnh |
| light / warmth | Cường độ 0.15–2.5, ấm lạnh −1 đến 1. Vật liệu minh họa điều khiển độ sáng và hướng chiếu theo pháp tuyến, kèm bóng tiếp xúc giả lập |
| duration | 0.4–60 giây trước căn nhịp. Câu ngắn dễ đọc hơn. Cảnh quá ngắn sau khi làm tròn sẽ báo lỗi |
| transition / fade | cut, dissolve, wipe, dip, iris. Thời lượng chuyển vào 0–2 giây, giới hạn 45% cảnh mới. Giữ khung cuối cảnh trước khi hòa cảnh để bảo toàn thời lượng |
| lead | Thời gian phụ đề sớm hoặc trễ ±0.4 giây so với cảnh |
| cue / cue_time | auto, none, click, paper, knock, keys, bubble, tap. Vị trí âm thanh trong cảnh tính theo tỉ lệ 0–1 |
| beat / bpm | Bật để căn mốc cắt tích lũy vào nhịp gần nhất, từ 40–220 BPM. Chương trình dùng BPM khai báo, không phân tích nhịp tự động từ MP3 |
| format / fps | 9:16, 16:9, 1:1. 12, 15, 24, 25, 30 hình/giây. 15 xuất 30 bằng cách lặp từng hình. Các mức khác giữ tốc độ gốc |
| cover / captions | Số cảnh chọn làm bìa tính từ 1. Bật hoặc tắt phụ đề trong video. SRT được ghi riêng |

## 4. Giọng và âm thanh riêng

Demo không thu hoặc lưu giọng. Nhạc nền và hiệu ứng có sẵn trong assets/audio. Đặt `music` thành chuỗi rỗng để tắt, `@moon` để dùng bản mẫu 16 giây hoặc tên file nhạc được phép sử dụng. Nhạc ngắn hơn phim sẽ lặp. Chỉnh `music_level`, `sfx_level`, `voice_level` trong khoảng 0–2. Với file riêng, dùng CLI và đặt đường dẫn tương đối so với film.json. Ví dụ các trường cấp phim

```json
{"voice":"voice.wav","music":"bed.mp3","words":"voice.json","phonemes":"mouth.json","voice_level":1.0,"music_level":0.55}
```

Chỉ thêm các trường có tệp tương ứng. Dùng `--fit-voice` để kéo thời lượng các cảnh theo tỉ lệ cho khớp tổng độ dài giọng, đồng thời bỏ căn BPM. Tự động giảm nhạc khi giọng vang lên. Nội dung phụ đề lấy từ text của từng cảnh.

- Có voice và không có mốc, khẩu hình ước lượng theo năng lượng âm thanh.
- Có words, đọc JSON của Whisper với word timestamps hoặc danh sách words gồm word, start, end. Phân loại phụ âm đầu và nguyên âm theo chính tả tiếng Việt. Đây là phép gần đúng.
- Có phonemes, ưu tiên mốc do bạn đặt, đơn vị giây từ đầu phim. Các hình miệng là M, A, E, O, U, F, rest. Ví dụ `[{"start":0.3,"end":0.46,"shape":"M"},{"start":0.46,"end":0.72,"shape":"A"}]`. Mốc thủ công có thể dùng không cần giọng.

Tùy chọn giọng ngoài qua script Fish Audio gốc ở legacy. Cấu hình biến môi trường FISH_API_KEY và FISH_VOICE_ID của giọng được phép sử dụng. Chạy `python may.py voices projects/demo/film.json --out projects/demo/voice.mp3`. Lệnh này gửi lời ra dịch vụ có thể tính phí. Thêm trường voice và dùng --fit-voice khi render. Chỉ lệnh voices gọi dịch vụ giọng.

## 5. Tự động từ đề tài

Chế độ TXT tách câu và chọn cảnh bằng từ khóa tiếng Việt. Nếu muốn phát triển một đề tài thành kịch bản, cấu hình MAY_AI_URL trỏ tới endpoint chat completions tương thích, MAY_AI_MODEL là tên mô hình, MAY_AI_KEY là khóa nếu dịch vụ cần. Có thể dùng máy chủ mô hình cục bộ tại localhost. Không đưa khóa vào JSON. Lệnh sau gửi đề tài tới máy chủ đã chọn và lưu kịch bản, sau đó dựng MP4. Bỏ --produce để duyệt trước.

```powershell
python may.py ai "Cậu bé đi tìm mặt trăng dưới đáy bể cá" --out projects/new/film.json --produce --quality preview
```

Mô hình chỉ cung cấp dữ liệu theo danh mục. Thêm bối cảnh hoặc hành động chưa có cần viết thêm hình học trong studio/scene.py, định nghĩa lựa chọn ở studio/catalog.py và bổ sung quy tắc trong studio/director.py. Mây không tự dựng mọi đồ vật có thể xuất hiện trong một câu bất kỳ.

## 6. Nguồn và giới hạn

Mã gốc trong legacy được giữ riêng từ https://github.com/nocmtriosmith-h1/hoat-hinh-2.5d-blender, commit 9a4ccab68a8533c25bae576de8193ec7bddb338d. README gốc ghi công Nhật Ký Sinh Tồn 15 Ngày Của Lộc. Repo gốc chưa nêu giấy phép rõ ràng. Hãy xác nhận quyền trước khi phân phối lại hoặc bán phần mã đó. Bản này không tự cấp phép lại mã gốc. Font Nunito kèm OFL.txt. Nhạc và hiệu ứng mẫu được tạo cho các bản demo. Không đính kèm API key hoặc giọng riêng.

Classic dựng lại cảnh của tập 1 trong một bản sao tạm, chuyển đường dẫn font, sửa khởi tạo vật liệu, khung sách và nền trời. Audio thuyết minh, bộ đếm lượt xem và phụ đề riêng của tác giả không nằm trong bản classic này. Tập 2 gốc vẫn ở legacy, cần dữ liệu riêng của tác giả nếu chạy trực tiếp. Quy trình mới độc lập với các dữ liệu đó. Xem KIEM-THU.md để biết phạm vi đã thử.
