# Mẫu chuẩn bị một tập

## Trạng thái duyệt

- Master plan đã được người dùng duyệt: chưa / có, kèm căn cứ xác nhận.
- Phiên bản nội dung tập:
- Content đã được người dùng duyệt: chưa / có, kèm căn cứ xác nhận.
- Chỉ tạo giọng và dựng video sau khi content được duyệt.

Theo [quy trình duyệt](APPROVAL-WORKFLOW.md), chỉ đi vào nội dung chi tiết từng tập sau khi master plan được duyệt.

## Vị trí trong chuỗi

- Số tập / tiêu đề:
- Kiến thức người xem đã có:
- Từ tập trước nối sang câu hỏi nào:
- Một ý chính cần giải thích:
- Câu hỏi mở dẫn sang tập sau:

## Lý thuyết

- Định nghĩa ngắn, thuật ngữ và thành phần liên quan:
- Sơ đồ hoặc ví dụ cụ thể:
- Giả định và phạm vi của kết luận:
- Tài liệu đúng phiên bản:

## Source POC

- Source ứng dụng, test và công cụ minh họa: chỉ Java/Spring Boot/Spring for Apache Kafka; Maven. Lab cũ chỉ dùng tham khảo thiết kế, cần chạy lại bản Spring.
- Kiểu thí nghiệm / bối cảnh theo [danh mục POC](POC-CATALOG.md):
- Thí nghiệm lên video:
- Phần thử thêm trong source:
- Hình ảnh bằng chứng:
- Đường dẫn hoặc snapshot source dành cho tập:
- SHA commit source / tag kafka-NN:
- JDK / Spring Boot / Spring Kafka / kafka-clients / Kafka broker / topology:
- Cấu hình `application.yml`, thuộc tính Kafka client và thuộc tính Spring listener container được tách rõ:
- `AckMode`, loại listener, error handler và transaction manager nếu bài có dùng:
- Lệnh dựng môi trường và lệnh chạy:
- Dataset / workload:
- Cấu hình ban đầu và giá trị có hiệu lực:
- Một biến thay đổi trong thí nghiệm:
- Các biến giữ nguyên:
- Dự đoán trước khi chạy:
- Kết quả thực tế, log hoặc số đo cần lưu:
- Giải thích khác biệt giữa dự đoán và kết quả nếu có:
- Lệnh dừng môi trường:

POC cho tập lý thuyết có thể chỉ quan sát một thành phần hoặc đọc output tối thiểu. Chỉ đưa tình huống lỗi khi tập đã chuẩn bị đủ kiến thức.

## Kịch bản video

1. Nối kiến thức đã học và nêu câu hỏi.
2. Giải thích khái niệm/cơ chế bằng sơ đồ hoặc ví dụ.
3. Chạy thực nghiệm ngắn, hiện source/config liên quan.
4. Chỉ ra bằng chứng và giải thích trong phạm vi thí nghiệm.
5. Chốt ý chính, trỏ source và nối câu hỏi sang tập sau.

Giọng đọc Hải Đăng local. Phụ đề giữ chính tả thuật ngữ. Nhạc chỉ bổ sung khi có yêu cầu phù hợp; cấu trúc mặc định tập trung giọng đọc và bằng chứng.

## Điều kiện hoàn thành

- Source và lệnh chạy tái hiện được thí nghiệm.
- Số liệu trong video khớp artifact của lần chạy được lưu.
- Mỗi kết luận có điều kiện áp dụng rõ ràng.
- Video không đòi hỏi một khái niệm chưa được giới thiệu mà không giải thích ngắn.
- Đã rà hình, nghe duyệt và kiểm tra phụ đề.
- Metadata có source, tài liệu và liên kết tập/playlist đã tồn tại.
- Source đã cập nhật lên repo và link công khai truy cập được trước khi phát hành video.
- Link source dẫn tới đúng commit của tập; repo có mục lục dẫn ngược về video sau khi có URL.
- Lời hướng dẫn mở source đúng với định dạng Shorts hoặc video thường.

Trạng thái: đề cương / đang làm POC / đã chạy POC / đã viết kịch bản / đã dựng / đã duyệt / đã đăng.
