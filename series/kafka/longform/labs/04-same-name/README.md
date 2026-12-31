# Bài 04 — trùng tên với bếp

Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka 4.4.0, một broker. Chỉ cần Docker và Make:

```sh
make replay
```

Mất khoảng mười phút (lần đầu lâu hơn vì tải thư viện). Mỗi bếp, mỗi ứng dụng là một tiến trình Java riêng. Mỗi cảnh dùng một topic mới ba partition; bếp làm mỗi đơn 50 ms.

| Cảnh | Làm gì |
| --- | --- |
| `khong-ai-doc-lai`, `co-nguoi-doc-lai` | ba bếp nấu 480 đơn tối; lần sau có thêm một nhóm mới đọc lại 3.000 đơn cũ cùng lúc |
| `trung-ten` | ứng dụng tích điểm dùng đúng tên nhóm của bếp, rồi đổi sang tên riêng |
| `keo-dai-cua-bep` | dời offset của nhóm bếp về đầu: lúc bếp đang mở, rồi lúc bếp đã tắt |
| `tinh-lai` | bản tích điểm lỗi; tính lại từ một mốc giờ vào chỗ riêng, so với tua ngay tại chỗ |
| `vao-dan-1..5` | một tới bốn bếp lần lượt vào nhóm, rồi một bếp nghỉ; cấu hình client mặc định (`classic`, `range`) |
| `vao-dan-moi-1..2` | như trên với `group.protocol=consumer` (assignor `uniform`) |
| `mot-thang` | 600 đơn rải 30 ngày, retention mặc định bảy ngày: nhóm mới còn đọc được gì |

Mọi sự kiện ghi vào `artifacts/replay.json`; lượt dùng trong bài nằm ở `videos/04-same-name/replay.json`. `content/reviews/04/v1/numbers.py` đếm lại từ JSON.

Điều kiện thí nghiệm:

- `group.protocol` và `partition.assignment.strategy` không đặt trong `application.yml`; sự kiện `CONFIG` ghi giá trị client thật sự dùng, `SNAPSHOT` ghi điều broker trả lời.
- Bếp được tắt bằng SIGTERM, rời nhóm đàng hoàng. Không có cảnh nào giết ngang.
- `group.initial.rebalance.delay.ms` là 0 (mặc định 3 giây).
- Sổ điểm và tin nhắn chỉ là sự kiện ghi ra; không có database, không gửi tin thật. Ứng dụng tích điểm cố ý không kiểm tra đơn đã cộng hay chưa.
- Ở `co-nguoi-doc-lai`, tích điểm mất thêm 1 ms mỗi dòng để việc đọc lại kéo dài qua giờ bếp nấu.
- Ở `mot-thang`, giờ ghi là giờ giả, `segment.ms` đặt 12 giờ và broker kiểm tra mỗi 2 giây để thấy việc dọn ngay. Với `segment.ms` mặc định, đơn cũ có thể còn lâu hơn bảy ngày.
- Số giây phụ thuộc máy, không phải phép đo hiệu năng.
