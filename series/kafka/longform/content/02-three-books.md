# Bài 02 — Bên trong topic: record, partition và offset

Định dạng 16:9, 16 cảnh, khoảng 3.000 từ, dự kiến 14–16 phút. Lời đọc gốc: `reviews/02/v4/FINAL.md`; `reviews/02/v4/build_story.py` sinh `story.json`, `evidence.json`, `pacing.json`, không sửa tay ba file đó.

## Người học mang về

- Một topic gồm một hay nhiều partition; trong một consumer group, mỗi partition chỉ giao cho một người đọc.
- Vì sao thêm bếp mà không nhanh hơn, và vì sao số partition là số bếp tối đa có việc.
- Offset chỉ có nghĩa trong một partition. Địa chỉ đủ là topic + partition + offset; offset không phải mã đơn.
- Một record có key, value, giờ, header. Kafka coi value là byte.
- Đổi lại tốc độ là mất thứ tự chung; thứ tự chỉ còn trong từng partition. Mở đường cho bài 03 về key.

## Thí nghiệm

`make party` trong `labs/02-three-books`: 240 đơn trong 6 giây, mỗi đơn nấu 50 ms, ba buổi trưa. Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka 4.4.0, một broker. Bằng chứng: lượt 1 (`party.json`); lượt 2 để đối chiếu (`artifacts/run2.txt`).

| Buổi | Xong sau (lượt 1 / 2) | Mỗi bếp | Chờ lâu nhất | Hàng chờ dài nhất |
| --- | --- | --- | --- | --- |
| 1 bếp, 1 partition | 12,93 / 12,98 giây | 240 | 7,07 giây | 132 |
| 3 bếp, 1 partition | 12,86 / 12,90 giây | 240 / 0 / 0 | 6,90 giây | 130 |
| 3 bếp, 3 partition | 6,10 / 6,10 giây | 86 / 59 / 95 | 0,27 giây | 7 |

Màn hình lấy offset làm mã đơn: còn 95/240 đơn. Dùng partition + offset: đủ 240. Offset 15 là đơn 47, 50, 46 ở ba partition; ở topic thanh toán, partition 0, là đơn 62.

## Giới hạn

- Số giây chỉ để so các buổi với nhau, không đo tốc độ Kafka.
- "Không đơn nào nấu hai lần" chỉ đúng khi các bếp chạy bình thường.
- Đơn 6 xong trước đơn 4 chỉ 5 ms ở lượt 1. Điều chắc chắn là Kafka không hứa thứ tự giữa hai partition.
- Tình huống giả định, chưa chạy: ba tên nhóm khác nhau (cảnh 4), dải đánh dấu dùng chung (cảnh 5), đặt/thêm/hủy với key trống (cảnh 15), công ty đặt trăm suất (cảnh 16).
- Key trống không có nghĩa là xoay vòng: client gom vào một partition theo từng loạt, nên lời chỉ nói "có khi".
- Share group có tồn tại trong Kafka mới; bài chỉ nhắc một câu, không dạy.

## Hình

`tools/longform/party.py`, dùng bộ nét của `diner.py`. Hàng chờ, số đơn, thanh tiến độ và đồng hồ đọc từ sự kiện thật. Bếp sáng đèn không bốc khói là bếp đang chạy mà không có việc; bếp tối là bếp tắt. Mỗi quyển giữ một màu cả bài.
