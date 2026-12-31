# Bài 09 — Gửi dữ liệu khi mạng lỗi: retry, timeout và xác nhận gửi

Trạng thái: đã có thí nghiệm và đề bài (`reviews/09/v1/DE-BAI.md`); chưa có kịch bản, chưa duyệt, chưa có giọng và hình.

## Người học mang về

- Gọi `send` xong chưa có nghĩa là gì. Có kết quả khi future xong, và kết quả đó chỉ đáng tin bằng `acks` cho phép.
- Bị báo hết giờ không có nghĩa là đơn chưa vào quyển. Đơn chưa tới và đơn tới rồi mất lời đáp cho cùng một câu lỗi.
- Client gửi lại thì Kafka nhận ra (idempotence, mặc định bật). Khách bấm lại là một lời gọi mới, Kafka không nhận ra; phải giữ nguyên mã đơn và chống trùng ở nơi nhận.
- Đổi `acks` thành 1 mà không ghi gì thêm thì mất luôn lớp chống trùng.
- `send` có thể đứng lại trong lúc gọi, tới `max.block.ms`, và giữ luôn luồng web của người không đặt món.

## Thí nghiệm

`make send` trong `labs/09-did-it-arrive`, hai mươi buổi, hai lượt, chừng hai phút rưỡi mỗi lượt. Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka 4.4.0, một broker. Mạng hỏng do một proxy TCP viết bằng Java.

| Buổi chính | Kết quả (hai lượt giống nhau) |
| --- | --- |
| Đứt mạng, hạn 6 giây | báo lỗi, quyển trống; bấm lại thành 1 dòng |
| Tới rồi, mất lời đáp, hạn 6 giây | cùng câu lỗi, quyển đã có đơn; bấm lại thành 2 dòng, 2 tô |
| Mất một lời đáp: mặc định, so với `acks: 1` | 8 dòng; 9 dòng |
| Mất mọi lời đáp, `acks: 1` | bấm một lần, báo lỗi, 9 dòng |
| Mạng câm, `acks: 0` | 12 khách được báo đã nhận, quyển có 6 |
| Đứt 15 giây, trang web 4 luồng | khách chỉ xem thực đơn đợi 13,2 (13,0) giây |

Dữ liệu lượt 1: `videos/09-did-it-arrive/send.json`; lượt 2 ở `labs/09-did-it-arrive/artifacts/`. Đếm lại: `reviews/09/v1/numbers.py`.

## Giới hạn

- Một broker, một bản sao: không nói gì về nhân bản, `min.insync.replicas` (bài 14), broker chết (bài 15).
- Chống trùng theo mã đơn chỉ là một ý ngắn; khóa nghiệp vụ và transaction database ở bài 16.
- Sự cố được đặt đúng chỗ để thấy hậu quả, không phải xác suất gặp. Khúc mạng thử là ứng dụng tới Kafka, không phải điện thoại tới ứng dụng.
- `send` bị giữ lúc mất mạng là hành vi của client 4.4.0 với mặc định `metadata.recovery.strategy=rebootstrap` khi mọi đường tới Kafka đều mất.
