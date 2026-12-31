# Bài 09 — mạng rớt, đơn đã vào quyển chưa?

Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, kafka-clients 4.4.0, broker Kafka 4.4.0, một broker. Chỉ cần Docker và Make:

```sh
make send
```

Mất khoảng hai phút rưỡi (lần đầu lâu hơn vì tải thư viện). Chạy vài buổi: `make send ONLY=chua-toi,toi-roi-mat-dap`. Mỗi buổi một topic, một ứng dụng Spring Boot, một producer và một sợi dây riêng, tối đa mười buổi cùng lúc.

**Sợi dây** (`Wire.java`) là một proxy TCP viết bằng Java nằm giữa ứng dụng và Kafka. Nó đọc ranh giới từng gói của giao thức Kafka nên biết gói nào là lời gửi đơn (Produce), gói nào là lời đáp. Ba kiểu hỏng: `dut` (cắt mọi kết nối, gọi lại bị từ chối), `im` (kết nối còn, gói nào vào cũng mất, hết sự cố thì kết nối cũ bị cắt), `chan-loi-dap` (đơn vẫn tới Kafka, lời đáp bị bỏ và kết nối bị cắt).

Hai lượt cho cùng kết quả về ai được nhận, ai bị báo lỗi, quyển có những đơn nào. Số giây ghi lượt 1, trong ngoặc là lượt 2.

| Buổi | Sự cố | Khách được báo | Trong quyển |
| --- | --- | --- | --- |
| `rot-ngan` | đứt 8 giây, mặc định | 16/16 đã nhận, lâu nhất 9,0 (8,8) giây | 16 dòng, không trùng, thứ tự xáo trộn |
| `rot-hai-phut` | đứt 130 giây, mặc định | lỗi sau 120,0 (120,0) giây; bấm lại được nhận | 1 dòng (lần bấm lại) |
| `rot-dai` | đứt 10,5 giây, hạn 6 giây | khách 4 lỗi sau 6,0; **khách 5 đợi 10,4 (10,5) giây rồi được nhận** | 17 dòng |
| `rot-dai-nho-dia-chi` | như trên, `metadata.recovery.strategy=none` | khách 4–10 lỗi cùng một lúc, khách 10 mới đợi 0,0 giây | 11 dòng |
| `chua-toi` | đứt, hạn 6 giây | lỗi; mạng về, bấm lại được nhận | lúc báo lỗi: 0; cuối: 1 |
| `toi-roi-mat-dap` | mất mọi lời đáp, hạn 6 giây | lỗi, **cùng câu lỗi như trên**; bấm lại được nhận | lúc báo lỗi: **1**; cuối: **2**, hai tô |
| `toi-roi-cung-ma` | như trên, bấm lại giữ nguyên mã đơn | như trên | 2 dòng cùng mã, một tô |
| `sot-ruot-ma-moi` | đứt 8 giây, bấm ba lần, mặc định | ba lần đều được nhận | 3 dòng, ba tô |
| `sot-ruot-cung-ma` | như trên, cùng mã | như trên | 3 dòng cùng mã, một tô |
| `mot-lan-mac-dinh` | mất đúng một lời đáp (đơn 5) | 8/8 | 8 dòng |
| `mot-lan-acks-1` | như trên, chỉ ghi `acks: 1` | 8/8 | **9 dòng, đơn 5 hai dòng** |
| `mot-lan-tat-chong-trung` | như trên, `enable.idempotence=false`, acks vẫn all | 8/8 | 9 dòng, đơn 5 hai dòng |
| `mat-mai-acks-1` | mất mọi lời đáp, `acks: 1`, hạn 6 giây | bấm một lần, **báo lỗi** | **9 dòng** của đơn đó |
| `im-acks-0` | mạng câm 2,75 giây, `acks: 0` | **12/12 đã nhận** | **6 dòng** |
| `im-acks-all` | như trên, mặc định | 12/12, lâu nhất 2,9 (2,9) giây | 12 dòng, đúng thứ tự |
| `web-moi-mo` | ứng dụng mở lúc chưa gặp được Kafka | 4 đơn lỗi sau 60,0 giây; **khách chỉ xem thực đơn đợi 58,1 (58,2) giây** | 0 |
| `web-dang-chay` | đang chạy thì đứt 15 giây | 5 đơn được nhận; khách xem thực đơn đợi 13,2 (13,0) giây | 5 dòng |
| `web-dung-mot-giay` | như trên, `max.block.ms=1000` | 1 nhận, 4 lỗi sau 1,0 giây; xem thực đơn đợi 0,5 (0,5) giây | 1 dòng |
| `bo-dem-day` | mạng câm, bộ đệm 64 KB, đơn 10 KB | 4 nhận; đơn 5, 6 bị giữ 3,0 giây rồi ném lỗi | 4 dòng |
| `don-qua-to` | mạng tốt, đơn 2 triệu byte | ném lỗi liền | chỉ có đơn sau |

`send` không phải lúc nào cũng trả về liền. Lúc dây vừa đứt, đơn đầu tiên trả về trong vài ms. Các đơn sau bị giữ ngay trong lời gọi cho tới khi mạng về: client của bản này mặc định `metadata.recovery.strategy=rebootstrap`, mất hết đường tới Kafka thì bỏ những gì đã biết về các quyển và hỏi đường lại từ đầu; chưa biết lại thì `send` đợi, lâu nhất `max.block.ms`. Đổi đúng một dòng đó thành `none` (`rot-dai-nho-dia-chi`) thì không lời gọi nào bị giữ vì chuyện này. Thí nghiệm chỉ có một broker, tức một cái đứt là mất hết đường.

Bằng chứng ghi vào `artifacts/send.json`; lượt dùng trong bài nằm ở `videos/09-did-it-arrive/send.json`. `content/reviews/09/v1/numbers.py` đếm lại từ sự kiện.

Điều kiện thí nghiệm:

- Mặc định, đọc từ log của client: `acks=-1` (all), `enable.idempotence=true`, `retries=2147483647`, `delivery.timeout.ms=120000`, `request.timeout.ms=30000`, `linger.ms=5`, `max.block.ms=60000`, `buffer.memory` 32 MB, `retry.backoff` 100–1000 ms, `reconnect.backoff` 50–1000 ms.
- Rút ngắn: "hạn 6 giây" là `delivery.timeout.ms=6000` cùng `request.timeout.ms=2000`. `bo-dem-day`: `buffer.memory=64KB`, `max.block.ms=3000`. `web-dung-mot-giay`: `max.block.ms=1000`. Các buổi web: Tomcat 4 luồng (mặc định tối đa 200).
- `acks: 1` hoặc `acks: 0` mà không ghi gì về idempotence thì client tự tắt nó, chỉ để lại một dòng mức INFO.
- Ứng dụng đợi future rồi mới báo khách. Các buổi thường: mỗi khách một luồng riêng. Các buổi web: HTTP thật qua Tomcat, controller trả future cho Spring MVC.
- Trước sự cố, ứng dụng đã hỏi được thông tin quyển (trừ `web-moi-mo`), chưa gửi đơn nào.
- Topic đặt `message.timestamp.type=LogAppendTime` để có giờ Kafka ghi. Một partition, một bản sao. Quyển được đếm bằng một consumer đi thẳng vào Kafka.
- Bếp ở các buổi bấm lại có kệ theo mã đơn, nằm trong bộ nhớ, không bị chết lần nào.
- Chưa thử: khúc từ điện thoại tới ứng dụng; nhiều broker; broker chết; ứng dụng chết trong lúc đợi; gói tới Kafka trễ sau khi ứng dụng đã báo lỗi.
- Mọi thứ chạy chung một container 2,5 lõi. Khoảng vài trăm ms từ lúc mạng về tới lúc có đơn đi tiếp tùy lúc client thử nối lại; đừng lấy làm số đo tốc độ.
