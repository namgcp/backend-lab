# Bài 01 — Kafka là gì? Ứng dụng viết buổi chiều vẫn biết chuyện buổi trưa

Định dạng 16:9, 18 cảnh, 2.764 từ, dự kiến 13–15 phút. Bản v5, viết lại từ đầu sau khi người dùng bác v3 ("nói không tự nhiên cứ dính tới source code", "content nó làm dở quá"). Lời đọc gốc: `reviews/01/v5/FINAL.md`; `reviews/01/v5/build_story.py` sinh `story.json` và `evidence.json`, không sửa tay hai file đó.

## Người học mang về

- Vì sao gọi thẳng buộc hai ứng dụng phải cùng chạy.
- Nói được bằng lời của mình: Kafka là cuốn sổ chung, ghi thêm vào cuối, ai cần tự đọc, mỗi bên một dải đánh dấu.
- Producer, broker, consumer, offset, topic, consumer group: mỗi từ gắn với một khoảnh khắc trong chuyện.
- Đọc xong dữ liệu vẫn còn, nên ứng dụng ra đời sau vẫn đọc được, đếm sai thì đọc lại.
- Khi nào không nên dùng Kafka.

## Thí nghiệm

`make lunch` trong `labs/01-spring-orders`: 60 đơn, 0,2 giây một đơn, bếp tắt sau đơn 15, bật lại sau đơn 30, chạy hai cách. Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka 4.4.0, một broker, một partition.

| | Gọi thẳng | Qua Kafka |
| --- | --- | --- |
| Khách gửi được | 41/60 | 60/60 |
| Đơn hỏng | 16–34 (19 đơn); lượt đối chiếu 18 | 0 ở cả hai lượt |
| Bếp làm | 41 | 60, đúng thứ tự, không lặp |

Hàng chờ lúc bếp mở lại: 20 đơn; đuổi kịp ở đơn 43 sau khoảng 1,5 giây; đơn 16 chờ 3,93 giây. Ứng dụng thống kê bật sau đọc đủ 60 đơn, 65 ms từ đơn đầu tới đơn cuối.

## Giới hạn

- Bếp tắt bình thường, không phải bị giết đột ngột. "Không lặp, không sót" chỉ đúng cho tình huống này.
- Tắt Kafka: ứng dụng gửi mới khởi động báo ConfigException vì không tìm được máy chủ. Không phải phép đo thời gian chờ; không nói "lỗi ngay".
- Hai nhánh chạy chồng thời gian trên cùng máy, không dùng để so tốc độ REST với Kafka.
- Ứng dụng thống kê đọc từ đầu nhờ cấu hình, không phải mặc định. Chuyện đếm sai ở cảnh 15 là tình huống giả định.
- Một lần bộ đo từng báo thiếu đơn 15: do `Process.destroy()` đóng luồng log của tiến trình con, không phải Kafka mất đơn. Đã sửa bằng `toHandle().destroy()`.

## Hình

`tools/longform/diner.py`: mỗi khung là hàm của tiến độ cảnh; lưới đơn, hàng chờ, thanh tiến độ và đồng hồ đọc từ sự kiện thật trong `evidence.json`. Tối đa 18 từ mỗi khung. **Bộ dựng MP4 (`produce.py`) chưa hỗ trợ kiểu `diner-v1`**: phải nối vào sau khi nội dung được duyệt, cho tiến độ hình bám theo mốc lời đọc.
