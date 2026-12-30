# Hướng dẫn nâng cấp Mây Studio 2.0

## 1. Các mốc cải tiến

| Mốc | Tính năng |
|---|---|
| 1.1 | Lưu dự án nguyên tử, xác thực ID, khóa cache theo mã build, đánh dấu build hoàn chỉnh, kiểm tra và khôi phục PNG. |
| 1.2 | Timeline dạng clip, chọn cảnh / seek video đã xuất, undo/redo, lưu và mở dự án local, nhập âm thanh và dữ liệu khẩu hình, HTTP byte range. |
| 1.3 | Tối đa 4 người/cảnh, thiết lập vai nói, màu/tóc/mặt và rig riêng; bóng tiếp xúc và camera tự mở rộng. |
| 1.4 | 6 bối cảnh bổ sung và 6 đạo cụ có vị trí/kích thước riêng. Tổng 9 bối cảnh (3 cũ), 8 loại đạo cụ (6 mới + mặt trăng, cá nóc). |
| 1.5 | 10 chế độ: diễn cảm xúc mặc định + idle, walk, run, jump, nod, shake_head, reach, wave, celebrate; chuyển vị trí, nối cảnh, camera giữ khung nhảy, khẩu hình đóng ở khoảng nghỉ. |
| 1.6 | Đạo diễn screenplay offline theo vai thoại, bối cảnh, từ khóa hành động/đạo cụ; AI endpoint mở rộng danh mục và xác thực đầu ra. |
| 2.0 | Series/hàng đợi nhiều tập, receipt SHA-256, tiếp tục sau gián đoạn và tự phục hồi bản xuất bị hỏng. |

## 2. CLI

```powershell
python may.py doctor
python may.py ui
python may.py screenplay projects/dialogue/script.txt --out projects/new/film.json
python may.py render projects/new/film.json --quality preview
python may.py render projects/ensemble/film.json --quality preview
python may.py render projects/actions/film.json --quality preview
python may.py series projects/series/series.json --out exports/series-demo --quality preview --threads 4
python -m unittest discover -s tests -v
```

`series` ghi mỗi tập vào thư mục ID; các tập có quality riêng trong manifest sẽ ghi đè tùy chọn CLI. Chạy lại đúng manifest và thư mục đầu ra; receipt xác minh nội dung trước khi bỏ qua. Nếu dừng giữa tập, cache PNG cho phép tiếp tục. Dừng hàng đợi trong UI chỉ dừng **sau khi tập hiện tại xong**. CLI có thể dùng Ctrl+C và chạy lại.

## 3. Hội thoại offline

```text
# Xưởng
Mây: [vẫy tay] Xin chào!
Linh: [gật đầu] Robot này đáng yêu!
Mây: Tớ có một món quà!
# Rừng
Linh: [nhảy] Tuyệt quá!
```

Dòng bắt đầu bằng # đặt môi trường. Tên trước dấu hai chấm tạo vai. Tối đa 12 vai cho một kịch bản, tự giữ 2 vai gần nhất trong cảnh; chỉnh thêm bằng editor/JSON. Dấu ngoặc vuông là chỉ dẫn diễn xuất, không đưa vào phụ đề. Đây là bộ đạo diễn theo quy tắc từ khóa, không phải mô hình ngôn ngữ offline. Lệnh `ai` vẫn gọi endpoint cấu hình của bạn khi yêu cầu, không tự tải mô hình.

## 4. Bổ sung JSON

Các trường cũ của v1.0 vẫn hợp lệ; không phải chuyển đổi.

```json
{
  "title":"Hai người bạn",
  "format":"16:9",
  "actors":{"Linh":{"palette":"mint","shape":"oval","hair":"bun","size":0.9}},
  "shots":[{
    "text":"Xin chào!",
    "set":"forest",
    "actor":"main",
    "speaker":"main",
    "emotion":"joy",
    "action":"walk",
    "action_speed":1,
    "x":-0.65,
    "to_x":0.2,
    "companions":[{"actor":"Linh","emotion":"curious","x":0.8,"action":"nod"}],
    "props":[{"kind":"gift","x":1.45,"y":-0.3,"scale":1.3}],
    "duration":2
  }]
}
```

- **companions:** tối đa 3 bên cạnh nhân vật chính; không dùng cùng một actor hai lần. Mỗi vai có emotion, pose, intensity, x, action, to_x, action_speed, continuous.
- **speaker:** một ID có mặt trong cảnh. Mốc lời toàn phim được áp cho người nói hiện tại.
- **action:** emotion, idle, walk, run, jump, nod, shake_head, reach, wave, celebrate. action_speed 0.25–2.5. x/to_x từ −1.65 tới 1.65. `continuous:true` lấy x cuối cảnh trước của cùng actor, cùng set và hòa chuyển tư thế tay đầu cảnh.
- **props:** tối đa 6; book, gift, lantern, plant, shell, robot. x −3..3, y −1..3, scale 0.4..2.
- **set:** roof, studio, reef, forest, classroom, cafe, beach, space, workshop.
- **media:** nhập trực tiếp qua editor sau khi lưu dự án; tối đa 28 MB mỗi file. Voice, music, words/phonemes được lưu trong thư mục dự án. CLI vẫn nhận đường dẫn tương đối theo JSON và hỗ trợ --fit-voice. UI không tự thực hiện fit-voice.
- **preview:** ảnh cảnh được render bằng Blender; không phải preview realtime. Timeline phản ánh độ dài theo FPS/BPM. MP4 đã xuất có thể seek theo clip.
- **series.json:** title, episodes [{id,film,quality?,fit_voice?}]. ID chữ/số/dấu gạch dưới/gạch ngang, không trùng. Output có MP4, BLEND, JPG, SRT, QA, plan.json và media riêng cần thiết để mang sang máy khác.

## 5. Kiểm thử

`qa/gate.py` chạy toàn bộ unittest, kiểm tra HTTP/JS, render thật, giải mã MP4 và kiểm tra trạng thái Blender; script QA cần Python, Node.js, Blender, FFmpeg. `qa/production_e2e.py` kiểm tra hàng đợi render nhiều tập thật. `qa/browser_optional.py` là bài kiểm tra Chromium/Playwright tùy chọn; cần cài browser thực thi. Các bài gate v1.1–v2.0 lưu báo cáo JSON và log tại thời điểm chuyển pha.

Không nhầm "PASS" của kiểm thử có phạm vi với chứng nhận sẵn sàng sản xuất chuyên nghiệp toàn diện. Chưa thực hiện thử nghiệm người dùng/thiết bị Windows hoặc AI/giọng thật, render Full HD dài.
