# Bài 01 — Kafka là gì? Tự chạy một luồng đơn hàng từ đầu đến cuối

Định dạng: 16:9, mục tiêu khoảng 15 phút. Lộ trình v4 đã duyệt; nội dung chi tiết v1 đã qua ba vòng chấm độc lập, chờ người dùng duyệt. Chưa tạo giọng hoặc video.

## Mục tiêu

- Gọi đúng vai trò producer, broker, consumer trong một luồng đơn hàng.
- Build và chạy hai ứng dụng Java/Spring Boot dùng KafkaTemplate và @KafkaListener.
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

## Kịch bản

Ba bản đầu đầy đủ nằm trong `content/reviews/01/`: A mở bằng bằng chứng gây tò mò; B đi từ thao tác build/run; C mở bằng yêu cầu kiến trúc và đánh đổi. Mỗi bản đầu có 20 cảnh. A thắng 3/4 phiếu; bản gửi duyệt đã sửa thành 26 cảnh, dự kiến 900 giây, đưa lượt chạy lên sớm và chia hình/lệnh đúng lời. Sau ba vòng, cả bốn góc nhìn không còn lỗi phải sửa; điểm cuối lần lượt 8,9 / 9,4 / 8,8 / 8,9. Đây là điểm nhận định của agent, không phải thử nghiệm với khán giả. Kết quả và hash bản cuối ở `content/reviews/01.json`.

Các ghi chú còn lại dành cho vòng sản xuất: đo nhịp giọng thật, đủ khoảng đọc lệnh/log, kiểm tra font sau mã hóa, giữ nguyên timestamp và chốt snapshot source khi phát hành. Không đổi lời hoặc lệnh sau duyệt mà không quay lại cửa nội dung.

## Tài liệu

- https://docs.spring.io/spring-boot/reference/messaging/kafka.html
- https://docs.spring.io/spring-kafka/reference/kafka/sending-messages.html
- https://docs.spring.io/spring-kafka/reference/kafka/receiving-messages/message-listener-container.html
- https://repo.maven.apache.org/maven2/org/springframework/boot/spring-boot-dependencies/4.2.1/spring-boot-dependencies-4.2.1.pom
