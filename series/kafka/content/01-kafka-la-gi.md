# Nội dung tập 01 — Kafka là gì? Dữ liệu đi từ nơi gửi đến nơi nhận như thế nào?

Kịch bản này là bản 2 do Codex viết và dựng, người dùng đã duyệt. Trạng thái và lời duyệt nằm trong `MASTER-PLAN.json`. Nguồn để dựng: [story.json](../videos/01-kafka-la-gi/story.json). Bản so sánh ban đầu nằm ở [trials/01](../trials/01/BRIEF.md).

## Mục tiêu

- **Câu hỏi chính:** Kafka đứng ở đâu khi dữ liệu đi từ nơi gửi đến nơi nhận?
- **Cần biết trước:** không cần kiến thức Kafka.
- **Xem xong hiểu được:** bên gửi đưa dữ liệu cho Kafka, Kafka lưu lại, bên nhận đọc từ Kafka. Hai bên không gọi trực tiếp nhau; đọc xong dữ liệu vẫn còn.

## Kịch bản

| Cảnh | Lời đọc | Tiêu đề trên hình | Nhãn |
| --- | --- | --- | --- |
| 1 | Bạn bấm đặt phở trên chương trình đặt món. Một chương trình khác ở bếp cần đọc được đơn này. Làm sao để hai chương trình trao đổi dữ liệu? | Bấm đặt món. Bếp nhận bằng cách nào? | Sơ đồ minh họa |
| 2 | Giả sử bên đặt món gọi thẳng cho chương trình bếp. Bếp đang tắt, nên cuộc gọi này thất bại. | Gọi thẳng cho bếp. Nhưng bếp đang tắt. | Sơ đồ minh họa |
| 3 | Với Kafka, hai chương trình không gọi thẳng cho nhau. Bên đặt món gửi thông tin đơn cho Kafka. Kafka là hệ thống nhận và lưu dữ liệu. | Đưa đơn cho Kafka. | Sơ đồ minh họa |
| 4 | Ở đây, dữ liệu là một đơn phở bò. Hãy hình dung Kafka như cuốn sổ chung cho các chương trình. | Đơn được lưu lại. | Sơ đồ minh họa |
| 5 | Chương trình bếp đọc thông tin đơn từ Kafka. Bếp đọc xong, đơn vẫn còn trong Kafka. Đọc không có nghĩa là xóa đơn. | Bếp đọc đơn. Đơn vẫn còn. | Sơ đồ minh họa |
| 6 | Đây là log chạy thật: bên đặt món đã gửi đơn. Bên bếp nhận được đúng mã đơn đó. Thông tin đã đi từ bên đặt món tới bếp, qua Kafka. | Cùng một mã đơn. Ở cả hai phía. | Trích log chạy thật |
| 7 | Bên gửi đưa dữ liệu vào. Kafka lưu lại để bên nhận đọc. Hai bên không gọi trực tiếp nhau. | Gửi. Lưu. Đọc. | Sơ đồ minh họa |
| 8 | Vậy nếu tắt chương trình bếp, rồi mới đặt món, đơn có mất không? Tập hai, bạn sẽ tự chạy và thử. | Tắt bếp trước. Đặt món sau. | Sơ đồ minh họa |

## POC và bằng chứng

Source: [labs/01-intro](../labs/01-intro/README.md). Kafka 4.4.0, confluent-kafka 2.16.2, một broker, một partition. `make demo` chạy ba lượt ngày 2026-12-27, mỗi lượt đạt 5/5 kiểm tra. Cảnh log dùng [evidence.json](../videos/01-kafka-la-gi/evidence.json); cảnh gọi thẳng chỉ là sơ đồ minh họa.

## Giới hạn của kết luận

- Không nói Kafka luôn tốt hơn gọi trực tiếp; so sánh đầy đủ ở tập 41.
- Kafka không giữ dữ liệu mãi mãi theo mặc định (tập 23); mất dữ liệu khi broker hỏng thuộc chặng 4.

## Nối tập

Tập 02 cho người xem tự chạy Kafka và trả lời câu hỏi “tắt bếp rồi mới đặt món, đơn có mất không”.
