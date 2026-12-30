# Bài 08 — Consumer crash và backlog: chỗ nào mất, chỗ nào lặp?

Trạng thái: đã có thí nghiệm và đề bài (`reviews/08/v1/DE-BAI.md`); chưa có kịch bản, chưa duyệt, chưa có giọng và hình.

## Người học mang về

- Chết ở đâu quyết định khách nhận mấy phần. Bưng rồi mới báo: chỉ lặp khi chết giữa bưng và báo (báo cả mẻ thì khoảng đó kéo từ tô đầu mẻ tới lúc báo xong). Báo rồi mới nấu: mất nếu chết ở bất cứ đâu từ lúc báo tới lúc bưng, tức là gồm cả lúc nấu.
- Kafka giao lại đơn, còn không bưng lần hai là việc của ứng dụng: nhớ theo mã đơn ở nơi đầu ra.
- Bưng và ghi sổ là hai việc thì vẫn còn kẽ. Đảo thứ tự chỉ đổi lặp thành mất. Muốn hết kẽ thì hai việc phải thành một.
- Lag đếm đơn chưa báo xong, không đếm phút khách đợi.
- Thêm người chỉ giúp khi còn quyển có việc để chia và nút thắt đúng là ở tay người nấu.

## Thí nghiệm

`make crash` trong `labs/08-lost-or-twice`: 26 buổi, chạy trọn hai lượt, mọi kiểm tra đạt. Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka 4.4.0, một broker, group protocol `classic`. Lượt 1: `videos/08-lost-or-twice/crash.json`; lượt 2: `labs/08-lost-or-twice/artifacts/crash-run2.json` (không vào git). `reviews/08/v1/numbers.py` đếm lại từ sự kiện và dừng nếu lệch với phần tổng kết của Java.

Bảng kết quả và điều kiện ở `labs/08-lost-or-twice/README.md`.

## Giới hạn

- Thời gian nấu là giả lập; số giây chỉ của quán thu nhỏ này.
- Sổ, kệ là tệp, chưa thử hai bếp cùng làm một mã đơn một lúc. Khóa nghiệp vụ và transaction database để dành bài 16, transaction Kafka bài 18, dead letter bài 21, chọn số partition theo tải bài 22.
- Bốn điểm chết là những điểm chọn sẵn, không phải xác suất gặp lỗi.
