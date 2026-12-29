# Bài 01 — một đơn hàng với Spring Boot và Kafka

Source ứng dụng, test và bộ chạy thí nghiệm đều là Java. Hai ứng dụng Spring Boot dùng chung một JAR, chọn vai trò bằng `LAB_ROLE`: producer dùng `KafkaTemplate`, consumer dùng `@KafkaListener`. Không có HTTP server trong bài này; đơn được gửi bằng lệnh để tập trung vào đường đi của dữ liệu.

## Môi trường

- Java 21, Spring Boot 4.2.1; BOM quản lý Spring Kafka 4.2.1 và kafka-clients 4.4.0.
- Kafka broker 4.4.0, một node làm broker/controller, topic `don-hang` có một partition và một replica.
- Docker Compose và Make. Build dùng image Maven 3.9.12/Temurin 21 nên không cần cài Maven trên host. `make demo` cần JDK 21 trên host để chạy bộ điều phối Java; có thể chạy các lệnh thủ công hoàn toàn bằng Docker.
- Listener dùng group `kitchen-long01`, protocol `classic`, `enable.auto.commit=false`, AckMode `RECORD`, không có transaction hoặc lưu nghiệp vụ ngoài Kafka. Producer đặt rõ `acks=all`, idempotence và các timeout trong `application.yml`.

## Tự chạy

Chạy từ thư mục chứa README này, Docker phải đang hoạt động. Lần đầu cần mạng để tải image và dependency. Các lệnh build không khởi động ứng dụng.

```sh
make build
make up
make consumer
make order ORDER_ID=DH-001
docker compose logs --no-color consumer
make group
```

Trong log, tìm dòng `LAB|...|SENT|DH-001|...` ở bên gửi và `LAB|...|RECEIVED|DH-001|...` ở bên nhận. Đối chiếu cả mã đơn, topic, partition và offset. `SENT` chỉ in sau khi future gửi hoàn tất thành công.

Thử khi consumer tắt, giữ nguyên Kafka và dữ liệu:

```sh
make consumer-stop
make order ORDER_ID=DH-002
make consumer
docker compose logs --no-color consumer
```

Thử khi Kafka tắt:

```sh
make kafka-stop
make order ORDER_ID=DH-003
# Lệnh trên phải trả mã lỗi và có SEND_FAILED; không bỏ qua lỗi này.
make kafka-start
make order ORDER_ID=DH-004
docker compose logs --no-color consumer
make down
```

`make down` chỉ dọn project Compose `kafka-series-long01`, đồng thời xóa volume dữ liệu của lab này. Không dùng nó giữa bước gửi khi consumer tắt và bước mở lại consumer. Thực hiện ở cuối thí nghiệm hoặc khi chủ động bắt đầu lại dữ liệu sạch.

## Giờ trưa 60 đơn (thí nghiệm chính của video)

```sh
make lunch
```

Chỉ cần Docker và Make, mất khoảng nửa phút. Cùng một giờ trưa chạy hai cách: ứng dụng khách gọi HTTP thẳng tới bếp, và gửi qua Kafka. Mỗi cách 60 đơn, 0,2 giây một đơn, không thử lại; bếp làm mỗi đơn 0,05 giây, bị tắt sau đơn 15 và được bật lại sau đơn 30. Sau đó một ứng dụng thống kê mới bật lên đọc lại từ đầu. Kết quả ghi vào `artifacts/lunch.json`; lượt dùng trong video nằm ở `videos/01-spring-orders/lunch.json` (gọi thẳng hỏng 19 đơn; lượt đối chiếu hỏng 18; qua Kafka đều 0).

Muốn hàng chờ dài hơn, tăng `START_AFTER` trong `LunchDemo.java`. Giới hạn: bếp được tắt bình thường, một broker, một partition; hai nhánh chạy chồng thời gian trên cùng máy nên không dùng số này để so tốc độ REST với Kafka. Nhóm đọc mới đọc được từ đầu là nhờ `auto-offset-reset: earliest`, không phải mặc định của Kafka.

## Chạy cả thí nghiệm nhỏ và lưu bằng chứng

```sh
make demo
```

Nếu JDK chưa nằm trên PATH, truyền `JAVA` là đường dẫn Java 21 trên máy. Bộ `EvidenceRunner` dùng Java để gọi Compose, kiểm tra mã thoát, xác nhận service đã dừng, đợi consumer nhận, xác minh offset đã commit trước lần dừng đầu và ghi log từng lệnh vào `artifacts/`. `artifacts/evidence.json` chỉ được tạo khi mọi kiểm tra đạt và `make down` đã xong. Bộ chạy bắt đầu bằng việc xóa dữ liệu cũ của riêng lab này. Nếu lần chạy lỗi, đọc `artifacts/demo.log` và các `*-command.log`; không dùng một evidence cũ làm kết quả của lần chạy lỗi.

## Giới hạn

- Chỉ một broker local, kết nối PLAINTEXT; đây không phải cấu hình production.
- Consumer tắt trong thời gian ngắn; thí nghiệm không chứng minh giữ dữ liệu vô hạn, chịu lỗi ổ đĩa hoặc mất điện.
- Gửi thành công không có nghĩa consumer đã xử lý nghiệp vụ thành công. Ở đây consumer chỉ in log.
- Khi container Kafka dừng, producer mới của lần chạy ghi `SEND_FAILED ConfigException`; log cảnh báo không phân giải được hostname `kafka` trong mạng Docker. Lỗi xảy ra khi chuẩn bị producer, chưa tới bước chờ future; đây không phải phép đo retry hoặc timeout. Không suy rằng mọi lỗi gửi đều xác định chắc dữ liệu chưa từng được ghi; trường hợp mất phản hồi cần thí nghiệm riêng.
- Bật lại Kafka giữ volume trong cùng lượt chạy để quan sát khôi phục; không mô phỏng mất toàn bộ dữ liệu broker.

Tài liệu đối chiếu: [KafkaTemplate](https://docs.spring.io/spring-kafka/reference/kafka/sending-messages.html), [listener container và AckMode](https://docs.spring.io/spring-kafka/reference/kafka/receiving-messages/message-listener-container.html), [BOM Spring Boot 4.2.1](https://repo.maven.apache.org/maven2/org/springframework/boot/spring-boot-dependencies/4.2.1/spring-boot-dependencies-4.2.1.pom).
