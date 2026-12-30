# Bài 07 — Consumer đổi người: rebalance và xử lý quá lâu

Trạng thái: đã có thí nghiệm và đề bài (`reviews/07/v1/DE-BAI.md`); chưa có kịch bản, chưa duyệt, chưa có giọng và hình.

## Người học mang về

- Kafka không thấy bếp. Nó chỉ thấy heartbeat. Bếp chết đột ngột thì tên vẫn còn trong nhóm tới khi hết `session.timeout.ms` (mặc định 45 giây), và người mở lại là một thành viên mới, phải đợi người cũ hết hạn. Hạn đếm từ lần cuối Kafka nghe tin người cũ, nên mở lại càng trễ thì lúc mở lên đợi càng ít.
- Với cách chia mặc định, có người vào lúc đó thì bếp đang khỏe cũng phải trả sổ và đứng đợi. `CooperativeStickyAssignor` để người đang làm giữ sổ mà làm tiếp. `group.instance.id` cho người mở lại nhận đúng chỗ cũ, đổi lại nghỉ thật thì Kafka cũng không biết.
- Heartbeat chạy ở luồng riêng nên đều đặn không có nghĩa là việc đang chạy. Đồng hồ thứ hai là `max.poll.interval.ms` (mặc định 5 phút): quá lâu không quay lại lấy mẻ mới thì chính client của bếp tự rời nhóm.
- Đơn lâu hơn giới hạn thì chuyền tay mãi: nấu xong nhiều lần mà dải không qua. Đếm thời gian cả mẻ, không đếm một đơn.
- Thêm người nhiều hơn số quyển thì có người đứng không.

## Thí nghiệm

`make rebalance` trong `labs/07-who-holds-the-book`: 18 buổi chạy trọn hai lượt, cộng buổi `mo-lai-sau-20-giay` thêm sau và chạy riêng hai lần (`late-reopen.json`). Sau đó chạy trọn cả 19 buổi thêm một lần, mọi kiểm tra đạt, món lâu vẫn được bắt tay tám lần, xong sáu lần, 36 đơn chưa ai nấu. Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka 4.4.0, một broker, group protocol `classic`. Lượt 1: `videos/07-who-holds-the-book/rebalance.json`; lượt 2: `labs/07-who-holds-the-book/artifacts/rebalance-run2.json` (không vào git). `reviews/07/v1/numbers.py` đếm lại từ sự kiện và dừng nếu lệch với phần tổng kết của Java.

Bảng kết quả và điều kiện ở `labs/07-who-holds-the-book/README.md`.

## Giới hạn

- Số giây gián đoạn chỉ của cụm thử này. Chưa chạy `group.protocol=consumer`.
- Vòng luẩn quẩn chạy với giới hạn 10 giây và đơn 15 giây, không phải 5 phút. Chỉ nhìn 75 giây; số lần nấu tùy lúc ngưng nhìn.
- Crash giữa xử lý và commit, mất, lặp, lag để dành bài 08.
