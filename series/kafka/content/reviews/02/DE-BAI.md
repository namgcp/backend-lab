# Đề bài tập 02 — Tự chạy Kafka local và đọc cấu hình tối thiểu

- Short dọc 45–90 giây, tiếng Việt, người xem là lập trình viên mới học Kafka, đã hoặc chưa xem tập 01.
- Tập 01 đã dạy: bên gửi đưa đơn cho Kafka, Kafka lưu, bếp đọc; đọc xong đơn vẫn còn. Tập 01 kết bằng câu hỏi: "tắt chương trình bếp rồi mới đặt món, đơn có mất không? Tập hai, bạn sẽ tự chạy và thử."
- Chưa dạy: producer, broker, consumer (tập 03), topic (04), partition, offset, consumer group.
- Sự thật đã chạy kiểm chứng: Kafka 4.4.0 khởi động bằng một lệnh docker compose; bếp mở rồi tắt; đơn DH-101 vẫn gửi thành công khi bếp tắt; hơn 5 giây sau mở lại bếp thì bếp nhận đúng DH-101. Chương trình trên máy kết nối được qua 127.0.0.1:29092, dùng kafka:9092 thì không; chương trình trong Docker thì ngược lại.
- Giới hạn: một máy Kafka, bếp tắt bình thường. Không được nói đơn không bao giờ mất.
- Code trên hình lấy nguyên văn từ compose.yaml và Makefile, tối đa 53 ký tự mỗi dòng.
- Tập 03 tiếp theo: "Producer, broker, consumer: mỗi bên làm việc gì?"
