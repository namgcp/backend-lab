# Bài 05 — giá trị nào có hiệu lực?

Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka 4.4.0, một broker. Chỉ cần Docker và Make:

```sh
make settings
```

Mất khoảng bốn phút (lần đầu lâu hơn vì tải thư viện). Mỗi buổi bật một ứng dụng Spring Boot mới, cộng thêm đúng một tệp trong `settings/`. Số dưới đây là lượt 1 / lượt 2; ghi một số là hai lượt giống nhau.

| Buổi | Khai báo | Kết quả |
| --- | --- | --- |
| `ten-binh-thuong` | tệp: `group-id: tich-diem` | nhóm thật `tich-diem`, bếp nấu đủ 120 đơn |
| `ten-theo-id` | tệp như trên, code `@KafkaListener(id = "bep")` | nhóm thật `bep`, bếp chỉ thấy 45 trong 120 đơn |
| `ten-tach-id` | như trên, thêm `idIsGroup = false` | nhóm thật `tich-diem`, đủ 120 |
| `ten-bien-moi-truong` | tệp như trên, biến môi trường ghi `bep` | nhóm thật `bep`, bếp chỉ thấy 45 trong 120 |
| `khong-ghi` | không ghi `max.poll.records` | 500; bếp phụ chờ 18,5 / 18,4 s, không được nấu đơn nào |
| `sai-tang` | `spring.kafka.listener.max-poll-records: 10` | vẫn 500, không dòng log nào nhắc |
| `sai-chinh-ta` | `max.poll.record` trong `consumer.properties` | vẫn 500, một dòng mức INFO cho mỗi consumer |
| `dung-cho` | `spring.kafka.consumer.max-poll-records: 10` | 10; bếp phụ chờ 1,1 / 1,1 s |
| `tang-chung` | `spring.kafka.properties` | 10 |
| `hai-dong-mot-tep` | `max-poll-records: 10` và `properties` ghi 500 | 500 thắng |
| `bien-moi-truong` | tệp 10, biến môi trường 500 | 500 thắng |
| `ghi-trong-code` | tệp 500, biến môi trường 500, `@KafkaListener(properties)` ghi 10 | 10 thắng |
| `nhu-cu` | đơn kèm ảnh 1,5 triệu byte, chưa nới gì | 3 khách thấy báo lỗi |
| `chi-noi-so` | chỉ nới topic | vẫn 3 khách thấy báo lỗi |
| `chi-noi-ung-dung` | chỉ nới producer | 20 khách được báo "đã nhận", trong sổ có 17 |
| `doi-tra-loi` | như trên, ứng dụng đợi Kafka trả lời | 3 khách thấy báo lỗi |
| `noi-ca-hai` | nới producer và topic | đủ 20 |
| `bo-rieng-cua-so` | nới producer, bỏ số riêng của topic | đủ 20, topic theo số của broker |
| `dia-chi-sai` | `bootstrap.servers` mở được nhưng broker trả lời `localhost:19092` | 4 khách được báo "đã nhận", trong sổ không có đơn nào |
| `dia-chi-dung` | địa chỉ dùng được trong mạng container | đủ 4 |

Bằng chứng ghi vào `artifacts/settings.json`; lượt dùng trong bài nằm ở `videos/05-which-setting/settings.json`. `content/reviews/05/v1/numbers.py` đếm lại từ JSON.

Điều kiện thí nghiệm:

- Giá trị có hiệu lực (`CONFIG`) lấy từ danh sách chính Kafka client in ra khi khởi động (`ConsumerConfig values`), không đọc từ tệp. Nơi khai (`ORIGIN`) lấy từ Spring Boot. Cấu hình topic và broker (`DESCRIBED`) lấy từ `AdminClient.describeConfigs`, kèm nguồn.
- Biến môi trường được truyền thật cho tiến trình con: `SPRING_KAFKA_CONSUMER_MAXPOLLRECORDS`, `SPRING_KAFKA_CONSUMER_GROUPID`.
- Phần bếp phụ: 400 đơn nhỏ có sẵn, hai partition, mỗi đơn 50 ms, bếp phụ vào sau 2 giây, giao thức nhóm `classic`. Một interceptor chỉ để đếm mỗi lần poll trả về mấy đơn.
- Phần ảnh: broker đặt sẵn `message.max.bytes` 4194304 trong `compose.yaml`; topic được tạo với `max.message.bytes` 1048588. Không nén.
- Phần địa chỉ: `delivery.timeout.ms` đặt 10 giây để khỏi chờ; mặc định 2 phút. Cổng 19092 không mở ra máy.
- Số 10 chỉ để thấy khác biệt, không phải lời khuyên.
