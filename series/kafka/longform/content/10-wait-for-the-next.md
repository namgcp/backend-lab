# Bài 10 — Đo rồi chỉnh producer: batch, linger và compression

Trạng thái: đã có thí nghiệm và đề bài (`reviews/10/v1/DE-BAI.md`); kịch bản v3 (`reviews/10/v3/FINAL.md`) qua bốn vòng chấm.

## Người học mang về

- Đợi thêm chỉ có ích khi có người tới kịp đi chung. Khách lai rai thì bắt đợi bao nhiêu cũng mỗi đơn một chuyến.
- Lúc đông, chuyến tự đầy. Người chịu con số đợi lớn là khách lẻ và mấy người chót.
- Đợi trả lời từng đơn rồi mới gửi đơn kế thì không có gì để gom; tăng linger chỉ làm chậm thêm.
- Túi to làm bớt chuyến, nén làm bớt byte. Đổi cả hai một lúc thì không biết cái nào có công.
- Đo cùng điều kiện: bỏ lúc mới mở, đo cả lúc vắng, nhìn người đợi lâu chứ không chỉ trung bình.

## Thí nghiệm

`make trips` trong `labs/10-wait-for-the-next`, hai lần chạy, chừng bốn phút mỗi lần. Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka 4.4.0, một broker. Đường tới Kafka được kéo dài thêm 40 ms đi về bằng một proxy Java (giả lập).

| Buổi chính | Kết quả, lần chạy 1 (lần chạy 2) |
| --- | --- |
| 20 khách khuya, đợi 0 / 5 / 100 ms | 20 chuyến ở cả ba; đợi 100 thì mỗi người chậm thêm chừng 100 ms |
| 1.000 khách một giây, đợi 0 / 5 / 100 ms | 117–121 / 102–113 / 14 chuyến (116–121 / 105–113 / 14) |
| Như trên, tắt gom | 1.000 chuyến, người cuối đợi 8 giây (8,2) |
| Một ngày, đợi 500 ms | trung bình 105 ms (106–115), khách khuya hơn 540 ms |
| 200 đơn, đợi từng đơn, linger 5 rồi 100 | 10 giây rồi 29 giây; gửi hết rồi đợi: 3 chuyến, 0,05 giây |
| 20.000 đơn: nén zstd; túi to gấp tám | byte còn 16%, thời gian không đổi; 272 xuống 34 chuyến, nhanh hơn 6–8 lần |

Dữ liệu lần chạy 1: `videos/10-wait-for-the-next/trips.json`; lần chạy 2 ở `labs/10-wait-for-the-next/artifacts/`. Đếm lại: `reviews/10/v1/numbers.py`.

## Giới hạn

- Không đưa ra bộ cấu hình tốt nhất. Mọi con số chỉ đúng với tải, dữ liệu và con đường giả lập này.
- Đường dài mà không hẹp: nén không nhanh hơn ở đây không có nghĩa là nén không bao giờ nhanh hơn.
- Một broker; tải của broker chưa đo.
