# Quy trình chuyển phiên bản

## 1. Cách quyết định

Mỗi mốc thuộc một trạng thái PLANNED, IN_PROGRESS, BLOCKED, FAIL hoặc PASS. Chỉ PASS cho phép bắt đầu mốc kế. Chưa đo, thiếu căn cứ, chỉ thử bằng mô phỏng trong khi yêu cầu dữ liệu thật hoặc thiếu quyền sử dụng đều là BLOCKED. Có bằng chứng đo không đạt là FAIL. Nếu thay đổi ngưỡng vì lý do chính đáng, ghi quyết định và phiên bản tiêu chí trước lần đo tiếp theo. Giữ lại cả các lần không đạt.

1. Kiểm tra tag trước, source sạch, tạo nhánh hoặc commit riêng cho công việc. Lập danh sách tệp sẽ sửa và hợp đồng phải giữ.
2. Chốt bộ thử, phân nhóm, đầu ra mong đợi, quy tắc chấm và ngưỡng. Chụp baseline trước sửa. Tách người, nhân vật và truyện giữa nhóm tinh chỉnh và nghiệm thu. Ghi phiên bản bộ dữ liệu, quyền dùng và hạn lưu.
3. Viết ca tái hiện lỗi. Thực hiện tối thiểu ba đầu việc của mốc và các ca biên. Chạy lại các bài tích lũy, gồm 71 bài gốc, giao diện, dựng thật, kiểm tra Blender và giải mã MP4. Dùng thư mục tạm cho thử hỏng tệp.
4. Chạy tiêu chí riêng từng đầu việc và thử xuyên mốc. Với thay đổi hình/tiếng, lưu ảnh gốc và ảnh dựng, đoạn so sánh, mốc thời gian và phép đo. Với thay đổi dữ liệu, chứng minh đọc lại dự án cũ và thao tác đi-về qua JSON.
5. Kiểm tra lỗi chặn, cập nhật phiếu, ghi bằng chứng và người xác nhận. Chỉ commit phát hành và gắn tag sau khi xác nhận đủ điều kiện. Nếu thất bại, giữ bản đã đạt trước đó, sửa ở mốc hiện tại và thử lại.

**Lưu ý về công cụ v3.0.** qa/checkpoint.sh có thể tự commit, thêm toàn bộ thay đổi và gắn tag ngay khi qa/gate.py thành công. Không chạy nguyên trạng cho v3.1–v4.0 trước khi bổ sung kiểm tra phiếu, giới hạn danh sách tệp đưa vào Git và chặn khi thiếu bằng chứng. Trạng thái PASS của bài thử nhỏ chưa thay thế nghiệm thu cả mốc. qa/demo.py và qa/auto.py ghi báo cáo, nên chạy ở bản sao riêng.

## 2. Bằng chứng tối thiểu

Trong bản làm việc mới tạo thư mục `qa/releases/<version>/`. Lưu plan, lệnh tái hiện, phiên bản công cụ, hệ điều hành, phần cứng, random seed, phiên bản tài sản, kết quả mong đợi và thực đo, lỗi, lần sửa, biên nhận và kết luận. Sao chép mẫu Phieu-nghiem-thu.json để điền. Với dữ liệu riêng tư chỉ lưu mã tệp và kết quả tổng hợp trong phần được phép chia sẻ. Không gửi dữ liệu gốc nếu không có quyền.

Bộ lệnh đối chiếu v3.0 từ thư mục làm việc đã cài dependencies, Node, Blender, FFmpeg và ffprobe.

```sh
python may.py doctor
python -m unittest discover -s tests -v
python qa/editor_http.py
python qa/auto.py
python qa/demo.py demo
```

Thử trình duyệt thật bằng qa/browser_optional.py khi có Playwright và Chromium hoạt động. Mốc v4.0 cần bổ sung kiểm thử đủ ma trận, công cụ hiện tại chưa có đủ lượt đó.

## 3. Cách tính và tránh chấm sai

| Chỉ số | Cách đo đề xuất |
|---|---|
| IoU | Diện tích giao chia diện tích hợp của mặt nạ nhân vật dự đoán và mặt nạ chuẩn, đo trên ảnh đầu vào trước cách điệu. Không phát hiện chủ thể trong ảnh hợp lệ tính 0. |
| Khớp tạo hình | Che tên, ID, màu nền và dấu gợi ý. Sắp ngẫu nhiên 5 ứng viên tương tự. Mỗi người chỉ thấy một lượt của từng ca trước khi xem đáp án. Ghi theo vai, góc và số lần phải sửa. |
| Độ nhất quán | So ba lớp gồm dữ liệu ghim, vật liệu thực sự gắn rig và nhân vật trong khung đã render. Báo riêng lỗi phần mềm tráo vai và lỗi người chấm nhận nhầm. Đổi áo được duyệt không tính là đổi người. |
| Nhãn tâm lý | Hai người gán độc lập dựa trên các câu trước và sau. Người thứ ba phân xử. Macro-F1 là trung bình F1 của từng nhãn chính, F1 bằng 2TP / (2TP + FP + FN). Từ chối đoán vẫn là một ca chưa đoán đúng. |
| Tự nhiên | Chấm mù 1–5 cho ánh mắt, chuyển trọng tâm, nhịp cảm xúc và phản ứng. Mức 1 là sai ý hoặc cử động gãy, 3 là hiểu được nhưng còn cứng, 5 là hợp lý trong cả đoạn. Đảo ngẫu nhiên thứ tự A/B, giữ lời, âm lượng và thời lượng tương đương. |
| Trượt chân và bám tay | Dùng tọa độ thế giới, đo độ lệch so với điểm tiếp xúc khi đang trụ hoặc đang nắm. Chia cho chiều cao rig ở tư thế chuẩn. Bỏ pha chân đang vung và pha vật đã rời tay theo nhãn chuẩn. |
| Khẩu hình | Đối chiếu thời điểm hình miệng trong video giải mã với mốc gán tay của từng người. Báo trung vị, P95, ca bỏ sót và độ lệch đồng hồ toàn phim. Không bỏ mốc thất bại khỏi mẫu. |
| FPS gốc | Đếm chỉ số thời gian nguồn đã tính và log render theo timeline. Phân biệt tư thế tĩnh chủ đích với nhân khung hậu kỳ. Kiểm tra đồng thời video đầu ra và nguồn. |
| Tự động hóa | Ghi tổng số tập yêu cầu, tập đạt ngay, tập cần sửa tay, tập chờ, lần thử và chi phí mỗi phút video đạt. Công khai mọi tệp chỉ dẫn nhập thêm, mọi bước giám sát và tác vụ mất phí. |
| Hiệu năng | Cùng máy, cùng seed, cùng độ phân giải và số mẫu. Chạy 3 lượt cache lạnh, 3 lượt cache nóng. Ghi thời gian trung vị và P95 theo cảnh, RAM tối đa, ổ đĩa và mức tiêu thụ API thực. Chưa có SLA thời gian trước đo nền. |

## 4. Phân tầng trước khi sản xuất

- Lỗi chặn tuyệt đối gồm tráo nhân vật, tráo giọng, mất dự án, rò khóa hoặc ảnh riêng, tệp giao hỏng, vượt ngân sách, tự duyệt phần suy đoán, thiếu lời trong chế độ bắt buộc. Không cho qua bằng điểm trung bình.
- Lỗi cần xem lại gồm che mặt, chữ quá nhanh, sai trục nhìn, thiếu góc tham chiếu và hành vi không chắc chắn. Đính kèm ảnh, thời điểm, vai và lý do. Cho người dùng sửa cục bộ.
- Tự sửa có giới hạn với lỗi kỹ thuật có thể đảo ngược. Không sửa nhận dạng, thay giọng, thay nội dung hoặc gọi lại một tác vụ tính phí chưa biết kết quả.
- Mỗi phiên bản có đường quay lại bằng tag cuối đã đạt và bản sao dự án cũ. Thử chuyển đổi trên bản sao trước khi thay thế bất cứ dữ liệu người dùng nào.
