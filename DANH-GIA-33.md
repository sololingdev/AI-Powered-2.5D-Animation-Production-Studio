# May25 Studio 3.3 Preview • Đánh giá sau khi dựng lại tập Tết

**Kết luận.** Lỗi gây nhiễu nhất ở giây thứ 9 là việc dùng lại người nhà làm quần chúng. Tách mỗi vai thành một hồ sơ vẫn chưa đủ nếu đường dựng riêng không kiểm tra ai vừa được vẽ. Vấn đề thứ hai là người xem không biết nhìn vào đâu khi tất cả cùng nhìn thẳng, cùng cười và cùng di chuyển. Ưu tiên phản ứng của người nghe, điểm tiếp xúc với vật và khoảng dừng sau một câu hỏi.

Bản làm việc là gói May25 Studio v3.2 Preview Lời dẫn. Gói đó chứa lõi Blender, không có trình dựng riêng của tập Tết. Phần dựng tập được viết lại theo kịch bản và mốc SRT của MP4 cũ. Các thay đổi ở đây nằm trong bản nguồn đóng gói. Chưa đồng bộ lên một Git remote.

## Đối chiếu tính năng

| Khâu | Chẩn đoán | Thay đổi và cách kiểm tra | Giới hạn |
|---|---|---|---|
| Mã vai | director.py cũ đã cấm một ID xuất hiện hai lần trong nhóm chính và phụ. Đoạn ngày hội vẫn nhân bản người trong gia đình ở lớp dựng riêng. | director.py kiểm tra cả khác biệt hoa thường và hồ sơ trùng khi bỏ kích thước. stage.cjs kiểm tra diễn viên và tạo hình mỗi khung, kể cả vai phụ. Ảnh lưu niệm có không gian riêng. | Kiểm tra dữ liệu, chưa so khớp độ giống bằng thị giác. Hai hồ sơ gần giống vẫn có thể qua. |
| Tạo hình | puppet.py vẽ sao cho mọi kiểu tóc. Đó là lý do ngay cả bà cũng mang dấu hiệu của Mây. | Chỉ vai main nhận sao mặc định ở Blender. Tập Tết cho Mây áo đỏ, bà tóc bạc, bác Tư kính tròn và máy ảnh. | Với phim mới nên chỉnh main theo thiết kế riêng. Tay và mặt phần lớn là hình vẽ cách điệu nhìn chính diện. |
| Diễn xuất | scene.py cộng dao động đầu, thân, bật và rung theo thời gian. motion.py lặp gật, lắc hết đoạn. | Bỏ lắc tự động, giảm nhún, gật/lắc một lần. Cỡ cảnh có chỉ định bỏ biểu tượng cảm xúc nổi. Tập dùng mắt, mí, mày, miệng, tư thế, hướng nhìn và khoảng im. | Miệng theo biên độ âm, chưa khớp từng phụ âm. Còn các tư thế giữ lâu và chuyển nét mặt theo trạng thái. |
| Máy quay | Lõi cũ có cỡ cảnh, DOF, camera phản ứng và chuyển động. Tập cũ thường dùng một toàn cảnh ngang. | Tách mái nhà, phố, cổng hội. Cận bức thư và nút lạt. Đổi điểm nhìn giữa Mây và bà. Giữ khung khi xem ảnh. | MP4 dùng Canvas nhiều lớp, phối cảnh vẽ và dịch lớp. Không có camera 3D tự do cho toàn tập. |
| Kịch bản | screenplay.py cũ có thể coi dòng mô tả không nhãn là lời của Mây. | studio/cut.py đối chiếu từng đoạn thoại trích dẫn với SRT. studio/script33.py xuất kế hoạch có diễn viên, điểm nhìn, nhịp, máy và người nói. | Bộ đọc TXT riêng cho cấu trúc tập này. Phim khác dùng mẫu JSON. Câu mô tả ý đồ, âm thanh, vị trí là ghi chú đạo diễn, không tự tạo đạo cụ hoặc bối cảnh. |
| Âm thanh | Bản trước thiếu 24 câu Mây và mất hai phần số liệu. | 52 lượt nói, một hiệu ứng Cá Nóc. Mỗi câu có WAV. Kiểm tra im lặng, thời lượng, hạ nền khi có tiếng. | Tập mới giữ giọng nam cũ cho bố và bác Tư. Còn sai dấu, nhất là giọng nam. Các vai tổng hợp cục bộ cùng nguồn âm sắc. Cần thu riêng nếu phát hành. |

## Điểm kiểm phim theo từng cảnh

| Thời điểm | Điều cần truyền đạt | Quyết định và chỗ nên xem kỹ |
|---|---|---|
| 00:00 | Tại sao bác ngạc nhiên? | Cho thấy nút lạt, giấu nội dung thiệp. Mây nói ngoài hình. |
| 00:08 | Đưa người xem về hôm trước | Mái ngói → phố → băng rôn. Trẻ chạy và người chở đào có mã riêng. Chuyển động đạp xe vẫn là cách điệu nhìn ngang. |
| 00:23 | Nhiệm vụ năm bánh | MC, phản ứng Mây và Cá Nóc, máy ảnh của bác Tư. |
| 00:40 | Phân biệt ba nguyên liệu | Nhắc lượng tham khảo cho năm bánh. Trở lại bà và Mây khi có câu hỏi về kẹo. |
| 00:55 | Rửa lá, Cá Nóc hiểu sai | Đẩy vệt nước sau lúc Cá Nóc xuống chậu. Lá và tay chưa mô phỏng lực tiếp xúc. |
| 01:10 | Chờ đợi | Cảnh tối, bát gạo và đậu có thời gian riêng, Mây ngủ gật. |
| 01:25 | Ba thao tác khác nhau | Làm nổi từng bát theo thứ tự. Phần sơ chế còn thiên về minh họa. |
| 01:38 | Tìm viên đậu | Để ánh mắt Mây hướng sang má phồng. |
| 01:50 | Khuôn | Nhìn từ trên, xếp các lá, trở về đối thoại. |
| 02:05 | Thứ tự năm lớp | Các lớp hạ dần vào nhau. Năm bảng THỊT là nhịp hài riêng. |
| 02:25 | Buộc vừa tay | Lạt chạy theo hai hướng. Chưa mô phỏng thao tác thắt nút bằng ngón. |
| 02:40 | Hỏng bánh | Liên tiếp đổ gạo, lệch lá, mắc lạt, ngã và bánh tam giác. Giữ hai bánh để so sánh. |
| 03:00 | Bước ngoặt | Từ máy ảnh sang ảnh cũ vắng bác Tư, cận bà, rồi khuôn trống. Gộp nhiều năm thành một hình đại diện. |
| 03:20 | Thời gian nấu | Tách con số của nhà Mây khỏi khoảng thời gian chung. Hơi nước nối nhịp chờ. |
| 03:37 | Cả nhà ngồi bên nhau | Mây hỏi, bà trả lời, trở lại hai người bên lửa. Đây là đoạn nên nghe thử để chọn giọng bà. |
| 03:57 | Bí mật | Che mặt thiệp, đổi ca người trông nồi rồi chuyển sang sáng. Rút gọn vớt, rửa và ép bánh. |
| 04:12 | Phần thưởng của khán giả | Lặp góc mở đầu, cho đọc thiệp, hạ bác Tư xuống tầm Mây. |
| 04:37 | Bác Tư bước vào ảnh | Máy đặt trên chân, Cá Nóc lao vào khung, giữ ảnh 2027. Phần bung khỏi cành còn đơn giản. |
| 05:06 | Cảnh sau danh đề | Bát trống, phản ứng Mây và chiếc lá kết thúc trò đùa. |

## Chạy trên Windows

Mở PowerShell tại thư mục May25. Dùng Python 3.12, Node.js 22 trở lên, FFmpeg và FFprobe trong PATH. Blender 4.3.2 đã được dùng để kiểm tra dự án mẫu. Không chép node_modules giữa các hệ điều hành.

~~~powershell
python -m pip install -r requirements-studio.txt
npm ci --ignore-scripts
npm test
python -m unittest discover -s tests
~~~

### Dựng lại đúng bản MP4

~~~powershell
python -m studio.cut
python tet/mix.py --original-men
python tet/build.py
~~~

Phim xuất ở thư mục cha của May25. Đã kèm các bản thu, hiệu ứng và nhạc cần dùng. Có thể bỏ hai lệnh đầu nếu giữ nguyên âm thanh. Bản dựng chia đoạn 10 giây. Sau lần dựng đầy đủ, thay riêng câu số 1 bằng tệp mono PCM16 24 kHz tại tet/wav/1.wav, chạy lại mix và dùng python tet/build.py 0 để dựng lại 10 giây đầu cùng đường tiếng toàn tập. Thay câu vắt qua ranh giới phải dựng cả hai đoạn. Bỏ --original-men nếu muốn dùng luôn các WAV riêng của bố và bác Tư. Tệp tet/cut.json ghi rõ số câu, mốc đầu cuối và vai. Không sửa tay riêng JSON này rồi chạy lại bộ đọc TXT.

### Dựng kịch bản mới và lồng tiếng

~~~powershell
python -m pip install piper-tts==1.9.3
python get_model.py
python -m studio.script33 Mau-kich-ban.json phim_moi
python -m studio.dub33 phim_moi vi.onnx
python may.py build phim_moi/dubbed.json --quality draft
python may.py render phim_moi/dubbed.json --quality hd
~~~

Mô hình tải một lần, có kiểm tra SHA-256. Piper tạo chuỗi âm vị. Gói npm onnxruntime-node chạy suy luận. Các mã giọng có sẵn là may, ba, me, bo, tu, mc, dan. Đổi giọng trong studio/voice.cjs. Nếu dùng Google Cloud, thay vi.onnx bằng google ở bước dub33. Cần tự cấu hình ADC và bật API, có thể phát sinh phí và nội dung lời thoại sẽ gửi đến Google. Chế độ này kiểm tra giọng hiện có trước khi gọi và chưa được chạy thật ở đây. Không lưu khóa vào repo.

Để thay một câu ở phim mẫu, giữ nguyên phim_moi/voices, đổi WAV theo id trong director.json rồi chạy python -m studio.dub33 phim_moi files. Mỗi cú máy có tối đa một câu, thời lượng sẽ tăng nếu bản thu dài. Dùng timed.json để đọc mốc sau căn tiếng. Câu không có lời bỏ hẳn trường lời. Cỡ reaction cần nhân vật nghe đứng thứ hai. Tọa độ x từ -1.65 đến 1.65, nhìn từ -1 đến 1. Các giá trị máy, bối cảnh và cảm xúc có trong studio/catalog.py cùng studio/world.py. Tên nghệ thuật của địa điểm không thay cho mã bối cảnh.

Mở demo33/Trich-canh-13.blend để xem rig, máy và hoạt ảnh mẫu 374 khung. Dự án Blender này minh họa mẫu JSON 4 cú máy. Nó dùng tài nguyên Blender có sẵn, khác tạo hình của MP4. Phần tiếng nằm ở demo33/voice.wav, được ghép ở hậu kỳ. Các lệnh mới dùng CLI. Giao diện v3.2 và bộ đọc cũ vẫn được giữ để mở phim cũ.

### Nguồn kỹ thuật

- [ONNX Runtime Node](https://onnxruntime.ai/docs/get-started/with-javascript/node.html)
- [Piper vi_VN-vais1000-medium](https://huggingface.co/rhasspy/piper-voices/blob/main/vi/vi_VN/vais1000/medium/MODEL_CARD) dùng dữ liệu VAIS 1000 Vietnamese Speech Synthesis Corpus, [nguồn dữ liệu](https://ieee-dataport.org/documents/vais-1000-vietnamese-speech-synthesis-corpus), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Bản thu đã đổi cao độ, tốc độ, căn thời gian và phối âm.
- [Google Cloud Text-to-Speech](https://docs.cloud.google.com/nodejs/docs/reference/text-to-speech/latest) và [danh sách giọng](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types).
- Nhạc, hiệu ứng và giọng nam từ các bản thu của dự án. Nền minh họa mới tạo cho tập Tết. Phông Nunito kèm giấy phép trong assets/fonts.
