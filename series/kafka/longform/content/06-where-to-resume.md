# Bài 06 — Consumer đọc tiếp từ đâu? Commit offset, auto commit và reset

Trạng thái: đã có thí nghiệm và đề bài (`reviews/06/v1/DE-BAI.md`); chưa có kịch bản, chưa duyệt, chưa có giọng và hình.

## Người học mang về

- Có hai vị trí: đang đọc tới đâu (nằm trong bếp, mất theo bếp) và đã lưu tới đâu (nằm ở Kafka). Mở lại chỉ còn cái thứ hai.
- Mặc định của Spring lưu sau mỗi mẻ. Mất điện giữa mẻ thì làm lại phần đã làm trong mẻ, không mất đơn.
- Lưu trước khi làm xong thì mất đơn. Giao việc sang luồng khác rồi trả về cũng là lưu trước khi làm xong.
- Auto commit tự nó không làm mất đơn khi listener làm xong mới trả về; nó làm lại nhiều hơn. Qua Spring 4.2.1, tắt đàng hoàng cũng không lưu nốt.
- `auto.offset.reset` chỉ được hỏi tới khi không có vị trí lưu, hoặc vị trí lưu trỏ vào chỗ không còn trong sổ. Kafka tự xóa vị trí lưu của nhóm vắng người lâu, nên dòng cấu hình nằm im nhiều tháng có thể thức dậy sau một kỳ nghỉ.

## Thí nghiệm

`make resume` trong `labs/06-where-to-resume`: 22 buổi có bếp Spring Boot và một buổi Kafka client trần. Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka 4.4.0, một broker. Lượt 1: `videos/06-where-to-resume/resume.json`; lượt 2: `labs/06-where-to-resume/artifacts/resume-run2.json` và `run2.txt` (không vào git). Hai lượt cho cùng số đơn ở mọi buổi, chỉ lệch thời gian. `reviews/06/v1/numbers.py` đếm lại từ sự kiện và dừng nếu lệch với phần tổng kết của Java.

Bảng kết quả đầy đủ và cấu hình có hiệu lực ở `labs/06-where-to-resume/README.md`.

## Giới hạn

- Một partition, một bếp, giao thức nhóm `classic`, record listener. Chưa thử batch listener, nhiều partition, giao dịch, `asyncAcks`, giao thức `consumer`.
- Vị trí 50 của auto commit tùy nhịp 5 giây và tốc độ nấu, không phải hằng số.
- "Nghỉ dài" chạy với hạn giữ vị trí 1 phút, không phải 7 ngày. "Dọn sổ" dùng lệnh xóa, không đợi hết hạn.
- Lý do auto commit không lưu khi tắt qua Spring: đọc từ log và bytecode (Spring gọi `unsubscribe()` trước `close()`), đối chiếu với client trần; chưa thử phiên bản khác.
- Rebalance để dành bài 07; mất, lặp và lag để dành bài 08.
