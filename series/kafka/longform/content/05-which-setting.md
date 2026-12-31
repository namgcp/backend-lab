# Bài 05 — Đọc cấu hình Kafka: đặt ở đâu và giá trị nào có hiệu lực?

Trạng thái: đã có thí nghiệm và đề bài (`reviews/05/v1/DE-BAI.md`); chưa có kịch bản, chưa duyệt, chưa có giọng và hình.

## Người học mang về

- Tệp cấu hình là điều mình mong. Muốn biết giá trị thật thì hỏi chính chương trình đang chạy (danh sách client in lúc khởi động) và hỏi Kafka (thành viên nhóm, cấu hình topic kèm nguồn).
- Ghi đúng số mà sai tầng hoặc sai một chữ thì ứng dụng vẫn chạy. Sai tầng Spring: không có dòng log nào. Sai tên key của Kafka: chỉ một dòng mức INFO.
- Thứ tự thắng đã thử: ghi trên `@KafkaListener` > biến môi trường > tệp; trong cùng tệp, `consumer.properties` > mục riêng của Spring Boot. `id` của `@KafkaListener` thành tên nhóm, thắng `group-id` trong tệp.
- Một giới hạn có thể nằm ở nhiều tầng. Nới một tầng có thể chỉ đẩy lỗi sang chỗ khó thấy hơn.
- Số riêng của topic thắng số chung của broker, dù broker ghi lớn hơn.
- `bootstrap.servers` chỉ là cửa hỏi đường. Địa chỉ dùng để ghi là địa chỉ broker trả lời.

## Thí nghiệm

`make settings` trong `labs/05-which-setting`: 20 buổi, mỗi buổi một topic mới, một tiến trình Spring Boot mới. Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka 4.4.0, một broker. Bằng chứng: lượt 1 (`videos/05-which-setting/settings.json`); lượt 2 để đối chiếu (`artifacts/run2.txt`, `artifacts/settings-run2.json`, không vào git). `reviews/05/v1/numbers.py` đếm lại từ JSON, độc lập với phần tổng kết của Java, và dừng nếu hai bên lệch.

**a) Tệp ghi tên nhóm `tich-diem`, 120 đơn, một bếp thật thuộc nhóm `bep`** (hai lượt giống nhau)

| Buổi | Nhóm thật | Bếp nấu | Tích điểm nhận |
| --- | --- | --- | --- |
| chỉ có tệp | tich-diem | 120 | 120 |
| `@KafkaListener(id = "bep")` | bep | 45 | 75 |
| thêm `idIsGroup = false` | tich-diem | 120 | 120 |
| biến môi trường ghi `bep` | bep | 45 | 75 |

**b) 400 đơn chờ sẵn, bếp phụ vào sau 2 giây** (lượt 1 / 2)

| Buổi | `max.poll.records` thật | Bếp phụ chờ | Bếp chính / phụ nấu | Xong sau |
| --- | --- | --- | --- | --- |
| không ghi | 500 | 18,5 / 18,4 giây | 400 / 0 | 20,5 / 20,5 giây |
| sai tầng | 500 | 18,5 / 18,5 | 400 / 0 | 20,5 / 20,5 |
| thiếu chữ s | 500 | 18,5 / 18,5 | 400 / 0 | 20,5 / 20,5 |
| đúng chỗ | 10 | 1,1 / 1,1 | 181 / 219 | 14,4 / 14,4 |
| tầng chung | 10 | 1,1 / 1,1 | 181 / 219 | 14,4 / 14,5 |
| hai dòng trong một tệp (10 và 500) | 500 | 18,6 / 18,5 | 400 / 0 | 20,6 / 20,5 |
| tệp 10, biến môi trường 500 | 500 | 18,5 / 18,5 | 400 / 0 | 20,5 / 20,5 |
| tệp 500, biến 500, annotation 10 | 10 | 1,1 / 1,1 | 181 / 219 | 14,4 / 14,4 |

**c) 20 đơn, ba đơn kèm ảnh 1,5 triệu byte; broker cho 4.194.304** (hai lượt giống nhau)

| Buổi | Producer cho | Topic cho (nguồn) | Báo đã nhận / báo lỗi | Trong sổ |
| --- | --- | --- | --- | --- |
| như cũ | 1.048.576 | 1.048.588 (topic) | 17 / 3 | 17 |
| chỉ nới topic | 1.048.576 | 3.145.728 (topic) | 17 / 3 | 17 |
| chỉ nới producer | 3.145.728 | 1.048.588 (topic) | **20 / 0** | **17** |
| như trên, đợi Kafka trả lời | 3.145.728 | 1.048.588 (topic) | 17 / 3 | 17 |
| nới cả hai | 3.145.728 | 3.145.728 (topic) | 20 / 0 | 20 |
| nới producer, bỏ số riêng của topic | 3.145.728 | 4.194.304 (broker) | 20 / 0 | 20 |

**d) Địa chỉ** (hai lượt giống nhau): hỏi `kafka:19092`, broker trả lời `localhost:19092`: 4 khách được báo đã nhận, 0 đơn trong sổ, lỗi tới sau 10 giây (đã đặt ngắn lại). Hỏi `kafka:9092`: đủ 4.

**Giá trị không ai ghi**: consumer in 120 giá trị. So với client Kafka trần, bản chạy qua Spring khác `enable.auto.commit` (`true` thành `false`) dù không ai ghi. Các khác biệt còn lại là do bài khai (tên nhóm, client id, `auto.offset.reset`, interceptor đếm đơn). Producer không khác gì ngoài client id.

## Giới hạn

- Con số 45 / 75 do mã đơn rơi vào hai partition và bếp cầm partition nào; hai lượt giống nhau vì cách xếp thành viên ở đây cố định. Đừng nói lúc nào cũng mất chừng đó.
- Bếp phụ chờ lâu vì cả 400 đơn đã nằm trong tay bếp chính. Đơn tới lai rai thì khác. Khoảng 1 giây ở buổi 10 đơn còn phụ thuộc nhịp heartbeat (mặc định 3 giây).
- 10 không phải con số nên dùng; chưa đo cái giá của mẻ nhỏ.
- Buổi "chỉ nới producer" có ghi ba dòng ERROR trong log ứng dụng. Mất âm thầm là đối với khách, không phải với log.
- Chưa thử: nén, sửa cấu hình broker lúc đang chạy, profile, dòng lệnh, config server, `spring.kafka.properties` đụng với tầng consumer, kết nối từ máy chủ ngoài container.
- Consumer không phải nới gì mà vẫn đọc được đơn 1,5 triệu byte (`max.partition.fetch.bytes` 1.048.576). Chỉ thử một topic một partition.
