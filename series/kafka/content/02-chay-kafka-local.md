# Nội dung tập 02 — Tự chạy Kafka local và đọc cấu hình tối thiểu

Trạng thái và lời duyệt nằm trong `MASTER-PLAN.json`. Nguồn để dựng: [story.json](../videos/02-chay-kafka-local/story.json).

## Mục tiêu

- **Câu hỏi chính:** tắt bếp trước, đặt món sau, đơn có mất không?
- **Cần biết trước:** tập 01. Cảnh đầu nhắc lại bếp và Kafka là gì cho người chưa xem.
- **Xem xong làm được:** bật Kafka trên máy, tự thử tắt bếp, và biết chỗ hay sai nhất khi kết nối.

## Kịch bản

| Cảnh | Lời đọc | Tiêu đề trên hình | Nhãn |
| --- | --- | --- | --- |
| 1 | Tắt bếp trước, rồi mới đặt phở. Đơn có mất không? Bếp ở đây là một chương trình, đọc đơn từ Kafka. Còn Kafka là nơi nhận và lưu đơn. | Tắt bếp trước. Đặt món sau. | Sơ đồ minh họa |
| 2 | Bếp đang tắt, mà đơn 101 vẫn gửi được. Hơn năm giây sau, mình mở lại bếp. Bếp nhận đúng đơn đó. Lần thử này, đơn không mất. | Bếp tắt, đơn vẫn gửi được. | Trích log chạy thật |
| 3 | Lúc bếp tắt, Kafka vẫn chạy. Kafka đã lưu đơn, nên bếp mở lại vẫn đọc được. | Bếp tắt. Kafka vẫn chạy. | Sơ đồ minh họa |
| 4 | Muốn tự thử, bạn cần Docker và mã nguồn của tập này. Lệnh này bật Kafka ngay trên máy bạn. Để đặt món và mở bếp, hãy làm theo file hướng dẫn đi kèm. | Bật Kafka bằng một lệnh. | Source của tập này |
| 5 | Trong cấu hình, dòng này mở cổng ra máy bạn. Nhưng mở đúng cổng, vẫn có thể không gửi được. Vì kết nối xong, Kafka báo lại: hãy gửi đơn tới địa chỉ này. Địa chỉ này phải là nơi máy bạn kết nối được. | Đúng cổng, vẫn có thể lỗi. | Source của tập này |
| 6 | Bếp tắt, bên đặt món vẫn gửi được. Kafka lưu đơn, nhưng không giữ mãi mãi. Bếp mở lại thì đọc đơn đã lưu. | Bếp tắt, đơn vẫn được lưu. | Một kafka, bếp tắt bình thường |
| 7 | Lần thử này, tắt bếp thì đơn còn. Vậy tắt chính Kafka thì sao? Tập ba, mình tắt từng bên để xem ai làm việc gì. | Tắt chính Kafka thì sao? | Sơ đồ minh họa |

Lời thoại 21 câu, cùng số câu với tập 01 (48,5 giây).

## POC và bằng chứng

Source: [labs/02-run-local](../labs/02-run-local/README.md). Kafka 4.4.0, confluent-kafka 2.16.2, một broker, một partition. `make demo` đạt 7/7 kiểm tra; cảnh log dùng [evidence.json](../videos/02-chay-kafka-local/evidence.json).

- Bếp tắt, đơn DH-101 vẫn gửi được; hơn 5 giây sau mở lại bếp thì nhận đúng đơn đó.
- Địa chỉ đúng và sai, cho chương trình trên máy và trong Docker (bốn trường hợp).
- Mở đúng cổng nhưng Kafka đưa lại địa chỉ sai: không gửi được, lỗi không tìm thấy tên `kafka`.

Lên video: trường hợp 1 và 3. Phần còn lại nằm ở “Thử thêm” trong README.

## Giới hạn của kết luận

- Chỉ nói “lần thử này, đơn không mất”. Một máy Kafka, bếp tắt bình thường, tắt khoảng 5 giây.
- Kafka không giữ đơn mãi mãi (tập 23). Tắt đột ngột ở tập 18; Kafka hỏng ở chặng 4.
- “Topic” có trong lệnh của Makefile nhưng chưa nhắc trong lời đọc; tập 04 giải thích.

## Nối tập

Tập 03 tắt từng bên, kể cả Kafka, để thấy mỗi bên làm việc gì.

## Kết quả chấm

Xem [reviews/02.json](reviews/02.json) và ba bản ban đầu trong [reviews/02](reviews/02/).
