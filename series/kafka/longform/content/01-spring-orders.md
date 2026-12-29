# Bài 01 — Kafka là gì? Tự chạy một luồng đơn hàng từ đầu đến cuối

Định dạng: 16:9, mục tiêu khoảng 15 phút. V1 bị bác phần code, v2 bị bác vì quá nhiều chữ. V3 giữ mạch bản B nhưng hình chuyển sang đối tượng, trạng thái và hành động; mỗi khung chỉ 5–13 từ, không bảng/khung chốt ý. Source Spring chỉ là bằng chứng/tài liệu đi kèm. Chưa tạo giọng hoặc video.

## Mục tiêu

- Gọi đúng vai trò producer, broker, consumer trong một luồng đơn hàng.
- Hiểu cách tự thử bằng lab Spring đi kèm; không cần đọc code trên màn hình để theo phần giải thích.
- Đối chiếu mã đơn, topic, partition, offset từ gửi/nhận thật; phần giải thích sâu về cấu trúc record dành cho bài 02.
- Tự thực hiện thí nghiệm consumer tắt, gửi mã mới, mở lại và đối chiếu; phân biệt với tình huống container Kafka dừng.
- Đọc kết quả gửi có điều kiện, biết dọn đúng môi trường lab.

## Kiến thức cần có

Java cơ bản, cách khởi động ứng dụng Spring Boot, terminal, Docker Compose và Make. Docker phải đang chạy; cần mạng cho lượt tải đầu. Build dùng Maven trong container; bộ điều phối tự động cần JDK 21 trên host. Bài không hướng dẫn cài toàn bộ môi trường từ máy chưa có công cụ trong 15 phút.

## Source và thí nghiệm

- Lab: `longform/labs/01-spring-orders/`; source ứng dụng, test và điều phối đều Java.
- Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka client/broker 4.4.0; Java 21, Maven container 3.9.12.
- Một broker/controller local, một partition, một replica; PLAINTEXT, `classic`, auto commit false, AckMode RECORD, không Kafka/DB transaction.
- Thực hiện ba tình huống: bình thường; consumer dừng rồi mở; Kafka dừng rồi phục hồi.
- Bằng chứng: `longform/videos/01-spring-orders/evidence.json`, gồm runtime thực tế, image digest, 11 quan sát, hash source, lệnh đã chạy và chẩn đoán DNS từ log thật.
- Log và output build đầy đủ tại `longform/labs/01-spring-orders/artifacts/`, không commit.
- Hai test Java đạt: future gửi lỗi trả mã thất bại; context Spring tạo được KafkaTemplate. Bộ điều phối tích hợp kiểm tra service dừng, trạng thái commit, gửi/nhận và dọn môi trường.

## Giới hạn của kết luận

- Consumer chỉ ghi log, không thực hiện nghiệp vụ bếp hoặc database; SENT không chứng minh nghiệp vụ đã xong.
- Consumer tắt trong thời gian ngắn, Kafka vẫn chạy và dữ liệu còn; không hứa lưu vô hạn hoặc không mất trong mọi sự cố.
- Một broker local không chứng minh chịu lỗi ổ đĩa, mất điện hoặc độ bền của cụm production.
- Khi container Kafka dừng, producer mới của lần này lỗi ConfigException vì hostname không phân giải được; đây không phải phép đo retry/timeout. Các lỗi gửi khác có thể có kết quả ghi chưa rõ.
- Timestamp dòng nhận DH-004 sớm hơn dòng SENT 2 ms; thứ tự in log ở hai tiến trình không phải thứ tự nhân quả bắt buộc. Không kết luận độ trễ từ hai dòng đó.
- Lượt phục hồi giữ volume, không thử mất dữ liệu broker. `make down` xóa dữ liệu riêng lab và chỉ chạy sau khi xong lượt thử.

## Kịch bản và hình v3

Ba bản v2 đầy đủ ở `content/reviews/01/v2/`: A mở bằng câu hỏi bếp tắt, B mở bằng một lượt gửi/nhận thật rồi tự thử, C mở bằng ý nghĩa chữ thành công. B được chọn 2/4 phiếu; A và C mỗi bản 1 phiếu. Bản sửa có 20 cảnh và ba trạng thái hình cho mỗi cảnh, dự kiến 900 giây. Phần source, cấu hình, constructor và code gửi/nhận không còn xuất hiện trong video. Kết quả chấm và hash của đúng bản v2 nằm ở `content/reviews/01.json`; v1 được giữ riêng làm lịch sử, không dùng điểm v1 để duyệt v2.

Vòng cuối v2: người mới 8,8; kỹ sư 9,3; người học video dài 8,8; biên tập 8,8. Cả bốn không còn lỗi phải sửa. Đây là nhận định agent, chưa phải thử với khán giả hoặc số đo giữ chân/thời lượng video.

V3 được cả bốn agent chấm lại độc lập theo phản hồi ít chữ: người mới 8,9; kỹ sư 9,2; người học video dài 8,5; biên tập 8,9, không còn lỗi phải sửa. Tiêu đề dài, thẻ giải thích và bảng đã bị bỏ khỏi hình. Trang review mở bằng gallery, lời đọc/ghi chú/tài liệu đặt trong mục mở riêng. Điểm không chứng minh video đã hấp dẫn suốt 15 phút; cần đo nhịp cùng giọng và chuyển động sau khi nội dung được duyệt.

Các ghi chú dành cho vòng sản xuất: đo nhịp giọng thật; hình chuyển theo lời; mỗi nhịp hướng dẫn tối đa một lệnh ngắn; kết quả thật chỉ trích ngắn để đối chiếu. Không dựng các khung preview thành video giữ nguyên nhiều giây. Giữ đúng bằng chứng và chốt snapshot source khi phát hành. Không đổi lời hoặc lệnh sau duyệt mà không quay lại cửa nội dung.

## Tài liệu

- https://docs.spring.io/spring-boot/reference/messaging/kafka.html
- https://docs.spring.io/spring-kafka/reference/kafka/sending-messages.html
- https://docs.spring.io/spring-kafka/reference/kafka/receiving-messages/message-listener-container.html
- https://repo.maven.apache.org/maven2/org/springframework/boot/spring-boot-dependencies/4.2.1/spring-boot-dependencies-4.2.1.pom
