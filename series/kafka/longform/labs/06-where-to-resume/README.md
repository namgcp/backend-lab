# Bài 06 — đọc tiếp từ đâu?

Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka 4.4.0, một broker. Chỉ cần Docker và Make:

```sh
make resume
```

Mất khoảng năm phút (lần đầu lâu hơn vì tải thư viện). Mỗi buổi một topic một partition, một group mới. `ca-1` là tiến trình bếp đầu tiên, bị giết (SIGKILL) hoặc tắt đàng hoàng (SIGTERM); `ca-2` là tiến trình mở lại với cùng cấu hình (riêng `don-so-none`: ca-1 dùng `earliest`, ca-2 mới dùng `none`). Đơn số N nằm ở offset N-1, nên "đã lưu 10" nghĩa là đọc tiếp từ đơn 11. Hai lượt chạy cho cùng số đơn ở mọi buổi.

| Buổi | Cấu hình (`settings/`) | Mở lại đọc từ đơn | Nấu hai lần | Không bao giờ nấu |
| --- | --- | --- | --- | --- |
| `mat-dien-batch` | mặc định Spring: AckMode BATCH | 11 | 11–15 | |
| `mat-dien-record` | RECORD | 16 | | |
| `mat-dien-bao-sau` | MANUAL_IMMEDIATE, nấu xong mới ack | 16 | | |
| `mat-dien-bao-truoc` | MANUAL_IMMEDIATE, ack rồi mới nấu | 17 | | 16 |
| `tat-dang-hoang` | mặc định, SIGTERM | 21 | | |
| `mat-dien-45-giay` | như `mat-dien-batch`, `session.timeout.ms` mặc định | 11, sau 44,4 giây | 11–15 | |
| `tram-don-batch` | mặc định, 100 đơn, giết ở đơn 76 | 71 | 71–75 | |
| `tram-don-auto` | `enable.auto.commit=true`, giết ở đơn 76 | 51 | 51–75 | |
| `tat-dang-hoang-auto` | `enable.auto.commit=true`, SIGTERM ở đơn 76 | 51 | 51–80 | |
| `client-tran-auto` | Kafka client không qua Spring, đọc 10 đơn rồi `close()` | (đã lưu 10) | | |
| `giao-viec-batch` | listener giao đơn sang luồng khác rồi trả về, BATCH | 101 | | 76–100 |
| `giao-viec-auto` | như trên, `enable.auto.commit=true` | 101 | | 76–100 |
| `nem-loi` | mặc định, đơn 16 luôn ném lỗi | | | 16, sau 10 lần thử |
| `nghi-ngan-earliest` / `-latest` | group đã có vị trí lưu | 11 / 11 | | |
| `nghi-dai-earliest` | Kafka đã xóa vị trí lưu của group | 1 | 1–10 | |
| `nghi-dai-latest` | như trên | 21 | | 11–20 |
| `don-so-earliest` | vị trí lưu trỏ vào đoạn đã bị xóa (11–20) | 21 | | 11–20 |
| `don-so-latest` | như trên | 31 | | 11–30 |
| `don-so-none` | như trên | không đọc, lỗi lặp mãi | | |
| `ten-moi-none` | group mới, `none` | container dừng | | |
| `ngay-dau-spring` | group mới, `latest`, giết ở đơn 6 của mẻ đầu | 1 | 1–5 | |
| `ngay-dau-khong-ghi-cho` | như trên, `AssignmentCommitOption.NEVER` | 11 | | 6–10 |

Bằng chứng ghi vào `artifacts/resume.json`; lượt dùng trong bài nằm ở `videos/06-where-to-resume/resume.json`. `content/reviews/06/v1/numbers.py` đếm lại từ JSON.

Điều kiện thí nghiệm:

- Record listener (`@KafkaListener` nhận từng `ConsumerRecord`), concurrency 1, `max.poll.records=10`, giao thức nhóm `classic`, `syncCommits=true`. Không khai error handler, Spring Kafka tự dùng `DefaultErrorHandler`. Cấu hình có hiệu lực ghi ở sự kiện `CONFIG` và `CONTAINER`.
- Mỗi đơn làm 100 ms ở ca-1. Đơn đang dở lúc mất điện được cho làm rất lâu để SIGKILL chắc chắn rơi vào giữa đơn đó.
- `position` lấy bằng `consumer.position()` ngay trong listener; `committed` hỏi bằng `AdminClient` cùng lúc.
- `session.timeout.ms` rút còn 6 giây ở mọi buổi trừ `mat-dien-45-giay`.
- Broker đặt `offsets.retention.minutes=1` (mặc định 10080, tức 7 ngày) để thấy Kafka tự xóa vị trí đã lưu của group không còn thành viên.
- Đoạn sổ bị dọn bằng `AdminClient.deleteRecords`, thay cho việc đợi hết hạn lưu.
- Với `nem-loi`, DONE nghĩa là listener chạy hết; đơn 16 không có DONE.
