# Mây 2.5D Studio • Lộ trình v3.1–v4.0

Điểm bắt đầu là v3.0. Mục tiêu là tạo một nhân vật 2.5D có thể biên tập từ ảnh đã chọn, duyệt một lần rồi dùng lại xuyên tập. Khi kịch bản đổi, người dùng chỉ cần chỉnh những cảnh bị ảnh hưởng. Mọi con số bên dưới là chỉ tiêu nghiệm thu đề xuất, chưa phải năng lực hiện tại.

## Thứ tự ưu tiên

1. **v3.1–v3.3** giải quyết danh tính, hình dáng và bộ xương. Chốt ID trước khi tạo ảnh để không phát sinh nhiều phiên bản nhân vật ngoài ý muốn. Tách điểm giống ảnh ban đầu khỏi độ ổn định khi diễn qua nhiều góc.
2. **v3.4–v3.6** nối chuyển động, biểu cảm và âm thanh trên cùng đồng hồ thời gian. Mỗi mốc phải có đoạn so sánh với bản trước.
3. **v3.7–v3.9** nối dữ liệu từng tập và tự động hóa. Dùng một kế hoạch chuẩn cho ba đường chạy gồm giao diện, dòng lệnh và MCP. Chạy ngoại tuyến được nếu đã có kịch bản, giọng và tài sản.
4. **v4.0** là mốc kiểm chứng bằng loạt phim thực trên máy đích. Chỉ phát hành sau khi đạt các điều kiện đã chốt.

## Trải nghiệm cần đạt

- **Tạo vai một lần.** Chọn ảnh → khoanh chủ thể → xem lớp tách và góc suy đoán → sửa khớp, màu, tỉ lệ → xem thử động tác → duyệt hồ sơ. Một ảnh không cho biết chắc phần bị che và phía sau. Giữ ghi chú nguồn cho từng thuộc tính.
- **Dựng có kiểm soát.** Nhập truyện → ghép tên với ID → xem kế hoạch tập và cảnh → sửa nhịp diễn, giọng, cỡ cảnh → khóa cảnh đã duyệt → dựng nháp rồi xuất.
- **Dựng tự động.** Nạp bản thảo và bộ hồ sơ đã duyệt → kiểm tra tài sản và chi phí → chạy hàng đợi → tự sửa lỗi kỹ thuật giới hạn → xuất video, dự án, phụ đề và báo cáo. Dừng đúng phần mơ hồ, không tự thay vai để chạy cho xong.

## Hợp đồng dữ liệu đề xuất

| Đối tượng | Phải giữ | Được thay đổi có kiểm soát |
|---|---|---|
| Nhân vật | ID, nguồn, phiên bản duyệt, đặc điểm nhận dạng, giọng mặc định | Quần áo, độ tuổi theo truyện, phụ kiện, biểu cảm và tư thế theo phiên bản |
| Tài sản | Mã tệp, phiên bản thuật toán, quyền dùng, hệ tọa độ và góc nhìn | Lớp hình đã duyệt, bộ xương và điểm bám có phiên bản mới |
| Diễn xuất | ID vai, câu gốc, mục đích, thời gian, trạng thái trước và sau | Cường độ, hướng nhìn, động tác, âm vị, chồng lời |
| Cảnh | Tập, ID cảnh, vai hiện diện, đạo cụ và chủ sở hữu, vị trí, liên kết bản thảo | Máy quay, nhịp, ánh sáng, khung ngang hoặc dọc |
| Tác vụ | Mã đầu vào, cấu hình, hạn mức, trạng thái, bằng chứng, biên nhận | Chạy tiếp, làm lại phần hỏng, quay lui |

Đường dẫn tên tệp ngắn bên dưới mặc định thuộc May25/studio, riêng may.py và qa nằm dưới May25. Xem thêm quy trình đo và kịch bản thử cùng thư mục.

## v3.1 • Khóa danh tính trước khi nhập ảnh

Một nhân vật có thể thay áo, đổi góc máy hoặc già đi theo kịch bản mà không bị nhận thành vai mới.

Phụ thuộc **v3.0 đạt**. Điểm tích hợp gồm `registry.py`, `director.py`, `production.py`, `web.py`, `projects.py`.

### v3.1-01

Tách character_id bất biến, revision, appearance_variant và voice_profile. Mỗi bản sửa ghi người duyệt, lý do, hồ sơ trước và sau. Tập cũ ghim đúng phiên bản.

**Nghiệm thu** — Tạo 4 vai, 3 bộ đồ mỗi vai, 30 tập đảo thứ tự. Ghim và mở lại đủ 30 tập, không có hoán đổi ID hoặc giọng. Thử cả 24 hoán vị.

### v3.1-02

Xây màn hình nhập ảnh theo từng vai, ghi mã tệp, nguồn, phạm vi sử dụng và vùng cắt. Lưu cục bộ mặc định. Phát hiện ảnh lặp, tên trùng và nhầm chữ có dấu.

**Nghiệm thu** — Thử 20 tình huống trùng tên, trùng ảnh, ảnh nhiều người và xung đột bí danh. Mọi trường hợp mơ hồ đều chờ chọn vai, không tự hợp nhất.

### v3.1-03

Dùng chung hàm xác minh cho CLI, giao diện, MCP và hàng đợi. Ghim tài nguyên hình, bộ xương, giọng và phiên bản trình tạo. Chuyển dự án cũ trên bản sao, hỗ trợ quay lại.

**Nghiệm thu** — Đưa vào 40 lỗi có chủ đích, gồm xóa khóa và tráo ảnh dưới cùng tên. Chặn 40/40 trước render. Đọc mẫu v1–v3, không thay đổi tệp gốc.

**Bàn giao** — Bàn giao lược đồ Registry, nhật ký thay đổi, bộ chuyển đổi hai chiều, trình so sánh hồ sơ và báo cáo 30 tập.

**Giới hạn** — Không cho sang v3.2 nếu giao diện và CLI xử lý khác nhau trên cùng hồ sơ.

## v3.2 • Tạo nhân vật 2.5D từ ảnh

Nhập một ảnh chính diện hoặc bộ 3–5 ảnh để tạo bản nháp có thể sửa và duyệt trước khi dùng.

Phụ thuộc **v3.1 đạt**. Điểm tích hợp gồm `reference.py`, `design.py`, `puppet.py`, `registry.py`, `editor.html`.

### v3.2-01

Kiểm tra độ nét, góc nhìn, vùng che, số chủ thể và ánh sáng. Cho chọn chủ thể, chỉnh viền, đặt mốc mắt, tóc, miệng, vai, khuỷu và đầu gối. Đánh dấu phần ảnh không cung cấp.

**Nghiệm thu** — Với 20 ca khó gồm ảnh thiếu chân, ngược sáng, bị che hoặc nhiều chủ thể, cả 20 phải hiện cảnh báo hoặc yêu cầu bổ sung đúng vùng. Không tự khóa hồ sơ.

### v3.2-02

Tách chủ thể và lớp tóc trước/sau, mặt, mắt, miệng, thân, tay, chân và phụ kiện. Ánh xạ hình dáng, màu, tỉ lệ vào thiết kế có thể chỉnh. Lưu mặt nạ và lớp tùy biến khi mẫu có sẵn không phù hợp.

**Nghiệm thu** — Dùng 20 nhân vật kiểm thử riêng, 3 ảnh mỗi vai có mặt nạ chuẩn. IoU trung vị ≥ 0,90 và phân vị 10 ≥ 0,80. Báo riêng nhóm ảnh thật và tranh minh họa. Không loại ca thất bại.

### v3.2-03

Xuất bảng nhân vật gồm ảnh gốc, bản nháp, bản chỉnh và 6 biểu cảm. Đánh dấu phần suy đoán từ một góc. Cho duyệt, sửa, quay lại và ghi revision mới vào Registry.

**Nghiệm thu** — Mỗi vai có 3 người chấm độc lập ghép bản nháp với 1 trong 5 ảnh cùng phong cách. Đúng ít nhất 54/60 lượt trước sửa. Báo riêng kết quả sau sửa, thời gian chỉnh và từng thuộc tính sai.

**Bàn giao** — Bàn giao trình tạo từ ảnh, các lớp PNG, mốc khớp, bảng đối chiếu và biên bản duyệt. Mục tiêu là nhân vật cách điệu có thể diễn.

**Giới hạn** — Chưa đạt nếu phần mềm chỉ đổi bảng màu hoặc dán ảnh nguyên khối. Chưa đủ dữ liệu chuẩn thì ghi BLOCKED.

## v3.3 • Giữ tạo hình ở nhiều góc và nhiều loại cơ thể

Cùng một vai vẫn dễ nhận ra khi quay đầu, cầm vật, thay đồ hoặc sang tập khác.

Phụ thuộc **v3.2 đạt**. Điểm tích hợp gồm `design.py`, `puppet.py`, `scene.py`, `motion.py`, `registry.py`.

### v3.3-01

Dựng hình trước, nghiêng ba phần tư trái/phải, nghiêng trái/phải và sau lưng. Giữ phụ kiện lệch bên đúng giải phẫu. Đánh dấu góc cần họa sĩ bổ sung.

**Nghiệm thu** — 12 vai × 6 góc × 4 biểu cảm cho 288 ảnh. Đúng 100% quy tắc phụ kiện bất đối xứng trong góc thấy được. Góc không đủ căn cứ yêu cầu duyệt.

### v3.3-02

Tách bộ xương người hai chân, thú bốn chân và robot khớp cứng. Mỗi loại có giới hạn khớp, điểm bám, thứ tự che khuất và danh sách hành động được hỗ trợ.

**Nghiệm thu** — Mỗi bộ xương thực hiện 6 động tác phù hợp. Mở lại Blender, kiểm tra thiếu lớp, khớp vượt giới hạn và vật liệu sai. Không chấp nhận lỗi nghiêm trọng.

### v3.3-03

So sánh nhận dạng trên hình render với bảng nhân vật đã duyệt, kết hợp kiểm tra khóa và vật liệu. Không phạt thay đổi biểu cảm hoặc bộ đồ đã cho phép.

**Nghiệm thu** — Render 30 đoạn ngắn chia 10 tập với 4 vai, 3 kiểu ánh sáng và thay đồ. Chấm mù đúng ≥ 95% trong 120 lượt, 0 lần đổi vai thật. Chặn toàn bộ 20 ca tráo tài nguyên cài sẵn.

**Bàn giao** — Bàn giao thư viện góc, ba bộ xương, bảng hành động tương thích và báo cáo sai lệch có ảnh từng trường hợp.

**Giới hạn** — Tệp khớp mã kiểm tra nhưng hình sai vai vẫn tính là lỗi.

## v3.4 • Chuyển động có trọng lượng và tương tác

Nhân vật biết lấy đà, đặt chân, chuyển trọng tâm, nắm và trao đồ vật. Video mẫu cung cấp quỹ đạo tham chiếu.

Phụ thuộc **v3.3 đạt**. Điểm tích hợp gồm `reference.py`, `motion.py`, `scene.py`, `world.py`.

### v3.4-01

Từ video được phép dùng, chọn người và đoạn, lấy mốc khớp theo thời gian, ghi độ tin cậy, làm mượt, xử lý cảnh cắt và dịch động tác sang rig. Cho sửa đường chuyển động.

**Nghiệm thu** — 12 video có 3 mức che khuất. So với mốc gán tay, sai số trung vị ≤ 5% chiều dài thân ở khớp nhìn thấy. 100% khoảng mất dấu dài hơn 0,3 giây phải đánh dấu để xem lại.

### v3.4-02

Thêm pha chuẩn bị, gia tốc, dừng, dư chuyển động và chuyển tiếp giữa clip. Khóa bàn chân theo mặt sàn và điểm tiếp xúc tay theo đạo cụ.

**Nghiệm thu** — Trên 20 chu kỳ đi/chạy, phân vị 95 độ trượt chân lúc trụ ≤ 2% chiều cao nhân vật. Không xuyên sàn quá 1% chiều cao ở bất kỳ khung nào.

### v3.4-03

Dùng một chủ sở hữu cho mỗi đạo cụ, sự kiện nhấc, chuyền, thả và nhận. Tạo phản ứng cho người nghe, nhìn đúng mục tiêu, tránh xuyên vật.

**Nghiệm thu** — 20 lần trao đèn hoặc nhận sao, không có vật trùng hay biến mất. Khoảng cách tay tới điểm bám ở phân vị 95 ≤ 3% chiều cao trong pha nắm.

**Bàn giao** — Bàn giao clip nguồn có quyền dùng hoặc dữ liệu thử tự tạo, lớp mốc khớp, video so sánh và số đo tiếp xúc.

**Giới hạn** — Không tính việc lấy nhịp chuyển cảnh hay chỉ chỉnh tốc độ máy quay là chuyển động lấy từ video.

## v3.5 • Đạo diễn tâm lý và biểu cảm tiếng Việt

Phân biệt lời nói, ý định, trạng thái trước đó và phản ứng người nghe để tránh lặp một nét mặt cho cả câu.

Phụ thuộc **v3.4 đạt**. Điểm tích hợp gồm `acting.py`, `screenplay.py`, `puppet.py`, `scene.py`, `series.py`.

### v3.5-01

Giữ 48 trạng thái cũ. Bổ sung mục tiêu, quan hệ, ký ức từng vai, cảm xúc chính/phụ, cường độ, nguyên nhân và độ tin cậy. Ưu tiên chỉ dẫn rõ của biên kịch.

**Nghiệm thu** — Bộ giữ kín 480 lượt thoại đã duyệt, tối thiểu 10 lượt mỗi nhãn chính, chia theo truyện. Macro-F1 ≥ 0,80. Báo điểm từng nhãn, ca bỏ qua và bảng nhầm lẫn.

### v3.5-02

Tách lời phủ định, trấn an, giấu buồn, ngập ngừng, mỉa mai và đổi ý. Giữ ngữ cảnh qua tập. Cho sửa diễn biến trên trục thời gian và khóa từng đoạn.

**Nghiệm thu** — 60 cặp câu cùng chữ khác ngữ cảnh, đúng cả hai vế ≥ 48 cặp. Tôn trọng 100% chỉ dẫn thủ công hợp lệ. Câu thiếu căn cứ phải nêu lý do cần xem lại.

### v3.5-03

Phối hợp mắt, mày, khẩu hình, nhịp thở, hướng nhìn, tư thế và khoảng nghỉ. Chuyển dần giữa hai nét mặt, tránh cắt cứng. Tách nhịp người nói và người nghe.

**Nghiệm thu** — 24 đoạn so sánh mù với v3.0, 3 người chấm mỗi đoạn. ≥ 51/72 lượt thích bản mới hơn, hòa vẫn tính vào mẫu. Điểm tự nhiên trung vị ≥ 4/5.

**Bàn giao** — Bàn giao bộ kiểm thử tiếng Việt, trình sửa từng nhịp biểu cảm, video A/B và phiếu chấm gốc.

**Giới hạn** — Không dùng câu mẫu đã viết quy tắc để thay cho tập kiểm tra độc lập.

## v3.6 • Giọng Việt đa vai và khớp khẩu hình

Gắn giọng theo vai, giữ đúng người nói khi đối thoại nhanh, ngắt lời hoặc có hai tiếng đồng thời.

Phụ thuộc **v3.5 đạt**. Điểm tích hợp gồm `dialogue.py`, `audio.py`, `scene.py`, `providers.py`, `post.py`.

### v3.6-01

Tách đường thoại mỗi vai, phiên bản giọng, cảm xúc, tốc độ, ngắt nghỉ và âm lượng. Nhận WAV hoặc TTS được phép sử dụng. Chọn chế độ bắt buộc có tiếng hoặc phụ đề.

**Nghiệm thu** — 4 vai, 120 câu và 20 đoạn có lời chồng. Không nhầm giọng, không mất câu. Thiếu giọng ở chế độ bắt buộc phải dừng rõ lý do trước xuất.

### v3.6-02

Căn chữ và âm vị tiếng Việt với âm thanh, chuyển thành hình miệng và trộn các hình lân cận. Ưu tiên mốc tay đã duyệt. Cho nghe và sửa theo khung.

**Nghiệm thu** — Dùng ≥ 300 mốc người gán trên tối thiểu 30 câu. Sai số tuyệt đối trung vị ≤ 60 ms và phân vị 95 ≤ 120 ms. Kiểm tra môi khép, nguyên âm dài, im lặng và nói chồng.

### v3.6-03

Trộn giọng, giảm nhạc khi có thoại, quản lý SFX và âm nền. Báo cáo mức đỉnh, lệch tiếng với hình, thiếu tệp và quyền sử dụng.

**Nghiệm thu** — Xuất 10 đoạn, không cắt đỉnh, true peak ≤ −1 dBTP, chênh thời lượng âm thanh và hình ≤ 1 khung của tốc độ gốc. Thử lại trên MP4 sau mã hóa.

**Bàn giao** — Bàn giao timeline từng vai, mốc âm vị, bản trộn, SRT, báo cáo độ lệch và đoạn thử hai người nói.

**Giới hạn** — Không coi tín hiệu mô phỏng là bằng chứng giọng thật. Giữ nguyên giới hạn của bản thu Mây đã bị chặn. Dùng bộ thử độc lập được phép.

## v3.7 • Biên kịch, dàn cảnh và tính liên tục

Một truyện dài trở thành loạt tập có mở đầu, cao trào, kết thúc và trạng thái được truyền qua các cảnh.

Phụ thuộc **v3.6 đạt**. Điểm tích hợp gồm `screenplay.py`, `series.py`, `cinema.py`, `world.py`, `reference.py`.

### v3.7-01

Nhận TXT, Markdown, DOCX, PDF, bổ sung OCR cho bản quét có màn hình soát lỗi. Chia theo sự kiện, nhân vật và thời lượng. Giữ chỉ dẫn tập tường minh và liên kết ngược tới đoạn nguồn.

**Nghiệm thu** — 20 bản thảo gồm 5 bản quét rõ. 100% dòng thoại có liên kết về nguồn, không mất hoặc lặp câu. Tỉ lệ lỗi ký tự OCR ≤ 3% trên bản rõ, vùng không chắc được đánh dấu.

### v3.7-02

Lập hồ sơ truyện theo tập, trạng thái trước/sau của đồ vật, thời gian, trang phục, vị trí, quan hệ và kiến thức mỗi vai. Chọn cỡ cảnh, trục nhìn, ánh sáng, phản ứng theo ý đồ.

**Nghiệm thu** — 10 tập, 100 cảnh, cài 30 lỗi nối cảnh. Phát hiện ≥ 28/30, không bỏ sót tráo vai hoặc đổi chủ đạo cụ trái kịch bản. Báo giả ≤ 5% trên 100 cảnh sạch đối chứng.

### v3.7-03

Tạo storyboard, phim nháp có thời lượng, kiểm tra bố cục ngang, dọc, vuông và chữ. Duyệt từng cảnh, khóa phần đã sửa. Tạo lại đoạn phụ thuộc khi sửa truyện.

**Nghiệm thu** — 30 cảnh × 3 tỉ lệ. Không mất chủ thể bắt buộc hoặc cắt chữ. Thử 10 lần sửa cục bộ và chứng minh 100% cảnh đã khóa, không liên quan giữ nguyên.

**Bàn giao** — Bàn giao hồ sơ truyện, bản đồ nguồn, storyboard, phim nháp, trình so sánh các lần sửa và báo cáo nối cảnh.

**Giới hạn** — Không tự thêm nhân vật hoặc đổi cốt truyện khi người dùng chọn chế độ bám sát bản thảo.

## v3.8 • Kết nối AI, API và MCP có kiểm soát

Dùng bộ kết nối theo năng lực, quản lý dữ liệu gửi ra ngoài, chi phí và lỗi dịch vụ.

Phụ thuộc **v3.7 đạt**. Điểm tích hợp gồm `providers.py`, `bridge.py`, `web.py`, `editor.html`, `dialogue.py`.

### v3.8-01

Nhập JSON, cURL và OpenAPI vào bản xem trước. Chọn endpoint, ánh xạ trường vào/ra, xác thực qua biến môi trường, dữ liệu ảnh và âm thanh. Hỗ trợ tác vụ bất đồng bộ, trạng thái, hủy và giới hạn thời gian.

**Nghiệm thu** — 30 cấu hình hợp lệ và không hợp lệ. 100% mẫu hợp lệ ánh xạ đúng, từ chối lệnh shell, URL chứa bí mật và dữ liệu sai cấu trúc. Không ghi khóa vào log, dự án hay ZIP.

### v3.8-02

Cùng một hợp đồng công cụ cho giao diện, CLI và MCP. Phân quyền đọc, dựng thử, dựng thật và gửi dữ liệu. Giới hạn nhà cung cấp và ngân sách, giám sát lượt gọi, xử lý lỗi quá tải và mất mạng.

**Nghiệm thu** — Tạo 20 lỗi mạng hoặc phản hồi sai. Không nhân đôi tác vụ tính phí. Khi chưa biết trạng thái thì dừng đối soát. Chặn 100% công cụ chưa được bật và chi phí vượt trần cấu hình.

### v3.8-03

Chạy thử máy chủ và máy khách MCP, dịch vụ chat, thị giác và TTS với dữ liệu thử có quyền dùng. Có đường chạy cục bộ khi không cấp khóa.

**Nghiệm thu** — Đối chiếu cùng yêu cầu từ CLI, giao diện và MCP. Có biên nhận thử thật cho từng năng lực được công bố, trên ít nhất 2 nhà cung cấp tổng cộng. Kiểm tra ngoại tuyến không phát sinh kết nối ra ngoài.

**Bàn giao** — Bàn giao mẫu cấu hình không chứa bí mật, nhật ký đã che dữ liệu và bảng năng lực thử thật, giả lập, chưa thử.

**Giới hạn** — Thiếu tài khoản, quyền gửi hoặc ngân sách thì ghi BLOCKED cho phần tương ứng. Không tự mua API hoặc hạ điều kiện nghiệm thu.

## v3.9 • Sản xuất hàng loạt và phục hồi

Một yêu cầu sản xuất chạy qua nhiều tập, tự kiểm tra và cho phép tiếp tục sau gián đoạn.

Phụ thuộc **v3.8 đạt**. Điểm tích hợp gồm `production.py`, `cache.py`, `series.py`, `post.py`, `web.py`, `may.py`.

### v3.9-01

Biểu diễn phụ thuộc theo tập, cảnh, khung, giọng và phụ đề. Mỗi bước có đầu vào phiên bản hóa, đầu ra, biên nhận, hạn mức CPU, RAM, dung lượng và khóa ghi. Cho tạm dừng, hủy và chạy tiếp.

**Nghiệm thu** — Từ một TXT, tự dựng 30 MP4 draft, mỗi tập ≥ 3 cảnh, 4 vai xoay thứ tự. Lần chạy lại không sửa gì phải bỏ qua 30/30 tập hợp lệ. Ghi thời gian, RAM, ổ đĩa, số lần gọi dịch vụ.

### v3.9-02

Phân biệt chỉ dựng nháp, chờ duyệt và tự xuất với hồ sơ đã duyệt. Tự sửa lỗi kỹ thuật có giới hạn. Dừng để duyệt khi đổi nhận dạng, thiếu giọng bắt buộc hoặc thiếu dữ liệu có quyền dùng.

**Nghiệm thu** — Gây 12 sự cố gồm dừng máy, tệp hỏng, cạn dung lượng, hết hạn yêu cầu và chạy trùng. Khôi phục 12/12 sau xử lý nguyên nhân, không mất tập, không ghi đè bản tốt.

### v3.9-03

Kiểm tra MP4 bằng giải mã, kiểm tra giọng, mặt, phụ đề, khung đen ngoài chủ đích và đồ vật. Xuất MP4, SRT, ảnh bìa, Blender, tệp dựng, mô tả và báo cáo theo tập.

**Nghiệm thu** — Sửa một câu phụ đề, một tệp giọng và một góc máy trong ba thử nghiệm tách biệt. Chỉ chạy lại phần chịu ảnh hưởng, không render 3D khi chỉ sửa chữ. Kiểm tra một bản sao trên máy khác.

**Bàn giao** — Bàn giao bảng điều khiển hàng đợi, nhật ký từng công đoạn, biên nhận đã kiểm tra và video phục hồi.

**Giới hạn** — Chỉ tính tự động trọn tuyến khi dùng đầu vào đã công bố và không sửa thủ công ẩn trong quá trình đo.

## v4.0 • Nghiệm thu và phát hành Studio

Chạy được từ gói mới trên máy đích, kiểm tra bằng sản phẩm hoàn chỉnh và bàn giao có thể tái lập.

Phụ thuộc **v3.9 đạt**. Điểm tích hợp gồm `may.py`, `editor.html`, `web.py`, `post.py`, `qa/browser_optional.py`, `qa/demo.py`.

### v4.0-01

Đóng gói trình kiểm tra môi trường, hướng dẫn cài, sao lưu và chuyển dự án. Thử giao diện trên trình duyệt thật ở Windows, Linux và macOS, đường dẫn có dấu, nhập ảnh, sửa vai, hoàn tác, lưu và xuất.

**Nghiệm thu** — 3 hệ điều hành × 2 trình duyệt mục tiêu × 8 thao tác chính. 48/48 thao tác đạt, không mất dự án. Ghi phiên bản thực tế, video hoặc ảnh bằng chứng và log lỗi.

### v4.0-02

Dựng một phim đối chiếu với v3.0 và một loạt mới từ ảnh được phép dùng, bản thảo và bộ giọng đã duyệt. Tách tốc độ dựng thật khỏi tốc độ đóng gói MP4. Xuất ngang và dọc 1080p.

**Nghiệm thu** — Loạt 10 tập, mỗi tập ≥ 60 giây, ≥ 4 vai lặp lại, ít nhất hai loại rig. 24 hoặc 30 khung gốc/giây, kiểm tra chỉ số khung nguồn, không nhân đôi 15 lên 30 để đạt chỉ tiêu. 0 lần tráo vai, sai giọng, mất câu hoặc mất tệp.

### v4.0-03

Chạy lại toàn bộ nghiệm thu, kiểm tra hồi quy đường cũ, so thời gian trên cùng cấu hình, ghi chi phí từng phút phim. Mở dự án Blender, kiểm tra tệp đính kèm trên bản giải nén sạch.

**Nghiệm thu** — 100% điều kiện bắt buộc từ v3.1–v3.9 có bằng chứng trên bản ứng viên. 0 lỗi chặn phát hành. Thử khôi phục mã và dự án từ gói cuối, kiểm tra dấu vân tay tệp và phát toàn bộ video.

**Bàn giao** — Bàn giao source, bản chạy, Git bundle, tài liệu, demo, bộ dự án, báo cáo kiểm thử, giới hạn đã biết và hướng dẫn quay lui.

**Giới hạn** — Chỉ gắn tag v4.0 khi mọi điều kiện đã đạt. Tách rõ nền tảng chưa thử và bản thử nghiệm chưa phát hành.
