# Bài 04 — Đọc lại dữ liệu, consumer group và cách chia việc

Trạng thái: đã có thí nghiệm và đề bài (`reviews/04/v1/DE-BAI.md`); chưa có kịch bản, chưa duyệt, chưa có giọng và hình.

## Người học mang về

- Tên nhóm quyết định hai chuyện: khác tên thì ai cũng đọc đủ, trùng tên thì chia nhau. Ứng dụng khác việc phải khác tên.
- Muốn đọc lại thì dùng nhóm mới. Không mượn, không kéo dải đánh dấu của nhóm đang làm việc thật.
- Trùng tên không báo lỗi. Việc hỏng ở phía bên kia: đơn đã vào tay ứng dụng khác thì bếp không bao giờ thấy.
- Đọc lại là làm lại. Tác động phụ (nhắn tin, cộng điểm) cũng xảy ra lại; muốn an toàn thì tính vào chỗ riêng, tắt tin nhắn, so xong mới thay.
- Tua theo giờ thì chọn mốc sớm hơn lúc bắt đầu sai, và mốc là giờ ghi đơn, không phải giờ ứng dụng đọc.
- Thêm người vào nhóm là chia lại cả nhóm. Người thừa ra không nhất thiết là người mới.

## Thí nghiệm

`make replay` trong `labs/04-same-name`. Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka 4.4.0, một broker, topic ba partition, mỗi vai một tiến trình. Bằng chứng: lượt 1 (`videos/04-same-name/replay.json`); lượt 2 để đối chiếu (`artifacts/run2.txt`, `artifacts/replay-run2.json`, không vào git). `reviews/04/v1/numbers.py` đếm lại từ JSON, độc lập với phần tổng kết của Java, và dừng nếu hai bên lệch.

| Cảnh | Lượt 1 | Lượt 2 |
| --- | --- | --- |
| Nhóm mới đọc lại 3.000 đơn cũ, rồi 480 đơn tối | đủ 3.480 | đủ 3.480 |
| Bếp trong buổi đó: nấu / chia lại partition / chờ lâu nhất (buổi không ai đọc lại) | 480 / 0 / 260 ms (288) | 480 / 0 / 271 ms (264) |
| Trùng tên nhóm với bếp, 240 đơn tối: bếp nấu / tích điểm lấy mất | 178 / 62 | 159 / 81 |
| Tích điểm trùng tên thấy bao nhiêu trong 240 đơn trưa | 0 | 0 |
| Đổi sang tên riêng | đủ 510 | đủ 510 |
| Dời dải của bếp: lúc bếp mở / lúc bếp tắt rồi mở lại | bị từ chối / nấu lại 240 | bị từ chối / nấu lại 240 |
| Bản lỗi: đơn mất điểm, khách sai điểm (trong 60) | 108, 52 | 108, 52 |
| Tính riêng từ mốc đúng: đọc / khách sai / tin nhắn | 385 / 0 / 0 | 385 / 0 / 0 |
| Tính riêng từ mốc muộn: đọc / đơn còn mất điểm / khách sai | 290 / 21 / 18 | 299 / 18 / 16 |
| Tua tại chỗ: tổng điểm (đúng là 600) / khách sai / tin báo lần hai | 877 / 58 / 277 | 877 / 58 / 277 |
| Bốn bếp ba partition, mặc định `classic` + `range`: người ngồi không là người cũ | 4 trong 5 lần | 5 trong 5 lần |
| Như trên, `consumer` + `uniform` | 0 trong 2 lần | 0 trong 2 lần |
| Sổ 30 ngày, giữ bảy ngày: nhóm mới đọc được | 140 trong 600 | 140 trong 600 |

## Giới hạn

- Số đơn bị lấy mất tùy partition nào rơi vào tay ứng dụng trùng tên (đơn tối chia 97 / 81 / 62). Hai lượt ra 62 và 81.
- Ai ngồi không, ai đổi partition ở `classic` + `range` là ngẫu nhiên: assignor xếp theo mã thành viên, mã này sinh ngẫu nhiên mỗi lần mở. Không nói "người cũ luôn bị đẩy ra".
- "Bếp không bị ảnh hưởng" là với 3.000 dòng trên một broker rảnh. Đọc lại hàng trăm triệu dòng vẫn tốn đĩa và mạng của broker; chưa thử.
- Sổ điểm và tin nhắn là sự kiện ghi ra, không phải database hay tổng đài thật. Ứng dụng cố ý không nhớ đơn nào đã cộng.
- Đơn bị lấy mất: đã theo dõi thêm khoảng 15 giây sau khi trả lại partition, bếp không quay lại. Lý do là offset đã được nhóm ghi nhận vượt qua.
- Tắt mọi thứ đàng hoàng. Chết ngang, commit lệch, rebalance lâu là bài 06, 07, 08.
- `mot-thang` dùng giờ ghi giả, `segment.ms` 12 giờ, kiểm tra mỗi 2 giây. Với `segment.ms` mặc định, dữ liệu có thể còn lâu hơn bảy ngày; bài 11 nói kỹ.
- Với `group.protocol=consumer`, partition đổi chủ phải đợi tới khoảng 5 giây mới có người đọc tiếp (chờ lâu nhất 4,2 tới 4,9 giây), dù các partition khác không bị đụng. Để dành bài 07.

## Lưu ý khi đọc số thời gian

Lượt 1 (23:45:51–23:55:09) có khoảng ba phút đầu chạy cùng lúc với một buổi thử của lab 05. Lượt 2 chạy một mình và cho cùng kết luận: khách chờ lâu nhất 264 ms khi không ai đọc lại, 271 ms khi có người đọc lại (lượt 1: 288 và 260). Khoảng trống lúc thay bản: 2,8 giây với 70 đơn ở lượt 1, 2,4 giây với 61 đơn ở lượt 2.
