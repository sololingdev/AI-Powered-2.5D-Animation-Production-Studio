# Ca thử xuyên mốc • Chiếc đèn đổi tay

Có thể dùng [bản thảo ba tập](Kich-ban-thu.txt) với [Registry Mây và Linh](../May25/projects/star/registry.json). Đây là dữ liệu đề xuất để phát hiện sai lệch, chưa phải phim mới. Bản v3.0 có thể dùng để so cấu trúc và ID. Các chỉ dẫn nâng cao chỉ trở thành điều kiện sau khi tính năng tương ứng được triển khai.

| Mốc | Ca cần dựng hoặc kiểm tra | Kết quả mong đợi |
|---|---|---|
| 3.1 | “Mây nhỏ” thay “Mây”, “Linh ơi” thay “Linh”, đảo lượt nói đầu tiên | main và Role2 giữ nguyên. Bản sao lỗi đổi “Mây” thành “May” phải dừng khi chưa cấp bí danh. |
| 3.2 | Nhập một ảnh rõ, một ảnh chỉ thấy mặt và một ảnh có cả hai nhân vật, sau đó nhập bộ nhiều góc | Chọn đúng chủ thể. Màu áo, tóc, tỉ lệ, kẹp hoa được so độc lập. Phần thiếu được ghi là suy đoán. |
| 3.3 | Quay Linh từ trái sang phải, cho Mây dùng áo khoác đã duyệt ở tập 2 | Kẹp hoa không tự đổi bên giải phẫu. Tháo áo khoác ở tập 3 phục hồi đúng thiết kế ban đầu. |
| 3.4 | Linh đưa đèn, Mây nhận bằng tay phải rồi bước lên hai bước | Đèn có một chủ sở hữu, không biến mất giữa hai khung. Linh buông đúng lúc. Chân trụ không trượt. |
| 3.5 | Cùng câu “Tớ ổn mà.” sau khi mất sao và sau khi tìm thấy | Lần đầu cố giấu lo, lần sau nhẹ nhõm. Linh chuyển từ trấn an sang chia vui, không sao chép nét mặt Mây. |
| 3.6 | Hai giọng được phép, một lượt ngắt lời, một khoảng im lặng. Xóa thử bản thu trên bản sao | Đúng khẩu hình mỗi người, không nhầm người nghe. Chế độ bắt buộc dừng khi thiếu tiếng. Chế độ phụ đề ghi cảnh không có giọng. |
| 3.7 | Cảnh chuyển từ hội đèn sang rừng. Máy quay đổi phía và tỉ lệ | Mây vẫn cầm đèn ở đầu tập 2. Ngôi sao còn trên cây cho tới lúc rơi xuống. Không che mặt hoặc cắt chữ. |
| 3.8 | Cho một dịch vụ trả lỗi quá tải giữa tác vụ, tắt mạng và thử công cụ chưa bật | Hiển thị rõ trạng thái, không gửi lại dữ liệu và không nhân đôi khoản tính phí khi chưa biết kết quả. |
| 3.9 | Hủy sau tập 1, tiếp tục, rồi làm hỏng MP4 tập 2 trên bản sao | Tập hợp lệ có biên nhận giữ nguyên. Chỉ phần hỏng được dựng lại. Liệt kê lý do và tệp đầu ra. |
| 4.0 | Mở gói mới trên máy chưa có cache, dựng lại với cùng hồ sơ và tài sản | Đủ 3 tập, đúng thứ tự. Phát và tua được, mở Blender không mất hình, SRT đồng bộ. Đây là ca bổ sung, không thay thế loạt nghiệm thu 10 tập. |

## Đường chạy tự động và đường có chỉ dẫn

Chạy lần A với văn bản, danh sách nhân vật đã duyệt và tài sản giọng cần thiết. Không đưa tệp directions vào lần A. Lần B cho phép biên tập viên chỉnh góc máy và diễn xuất. Ghi chênh lệch thời gian, lỗi và số thao tác. Lưu báo cáo riêng cho hai lần. Dùng các đoạn cùng tình huống nhưng nhân vật và lời thoại mới làm bộ kiểm tra độc lập.

## Lệnh thử cấu trúc hiện có

Từ thư mục gốc ZIP, sau khi đã cài môi trường, chạy lệnh sau. Thư mục đầu ra nên là thư mục mới.

```sh
cd May25
python -m studio.series --input ../Ke-hoach/Kich-ban-thu.txt --registry projects/star/registry.json --title "Chiếc đèn đổi tay" --out build/kiem-tra-context
```

Lệnh chỉ tạo kế hoạch. Muốn dựng bản thử v3.0, thêm `--produce --quality draft`. Chưa có ảnh và giọng mới trong thử nghiệm này. Các câu chỉ dẫn trong ngoặc vuông cho biết ý đồ mong đợi, không có cam kết rằng bản v3.0 đã hiểu hết.
