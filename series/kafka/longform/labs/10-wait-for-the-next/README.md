# Bài 10 — gom đơn đi chung chuyến: đợi bao lâu là vừa?

Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, kafka-clients 4.4.0, broker Kafka 4.4.0, một broker. Chỉ cần Docker và Make:

```sh
make trips
```

Mất khoảng bốn phút (lần đầu lâu hơn vì tải thư viện). Chạy vài phần: `make trips ONLY=vang,dong` (các phần: `vang`, `nhap`, `dong`, `ngay`, `quyen`, `nen`, `mo-cua`).

**Con đường** (`Road.java`) là một proxy TCP viết bằng Java giữa ứng dụng và Kafka. Đường `xa` giữ mỗi gói thêm 20 ms mỗi chiều, đi về 40 ms, **giả lập**, không giới hạn số byte mỗi giây. Đường `gan` không thêm gì. Proxy mở từng gói Produce ra đếm: một gói là một **chuyến**, trong chuyến có một hay nhiều **túi** (record batch, mỗi túi của một quyển), trong túi có nhiều đơn. Số đơn được đối chiếu ba nơi: số đã gửi, số proxy đếm, số dòng Kafka đang giữ.

Mỗi buổi chỉ khác mặc định đúng những dòng ghi trong `settings/`. Bằng chứng chính là số chuyến, số túi, số byte. Thời gian đo lặp lại, đổi thứ tự sau mỗi lượt đo; `a–b` là thấp nhất và cao nhất giữa các lượt đo. Ngoài ngoặc là lần chạy 1, trong ngoặc là lần chạy 2.

| Buổi | Tải | Chuyến | Đợi trung bình (ms) | Ghi chú |
| --- | --- | --- | --- | --- |
| `vang-0` | 20 khách, 250 ms một người | 20 (20) | 44–48 (44–46) | |
| `vang-5` (mặc định) | như trên | 20 (20) | 51–53 (50–53) | |
| `vang-100` | như trên | **20 (20)** | **146–147 (145–148)** | đợi thêm mà không ai đi chung |
| `gan-vang-0`, `gan-vang-5` | như trên, đường gần | 20 (20) | p50: 2 và 8–9 (2–3 và 8) | |
| `dong-0` | 1.000 khách trong 1 giây | 117–121 (116–121) | 60–61 (60–62) | tự gom dù `linger.ms=0` |
| `dong-5` (mặc định) | như trên | 102–113 (105–113) | 49–56 (49–53) | |
| `dong-100` | như trên | **14 (14)** | 82–84 (82–83) | túi đầy trước khi hết 100 ms |
| `dong-khong-gom` | như trên, `batch.size=0` | **1.000 (1.000)** | 4.016–4.018 (4.115–4.157) | **người cuối đợi 7,9–8,0 (8,2–8,3) giây** |
| `gan-dong-0`, `gan-dong-5` | như trên, đường gần | 603–955 và 158–169 (621–936 và 170–175) | 2–12 và 5–11 (3–11 và 4–8) | dao động theo máy |
| `ngay-5` (mặc định) | 1.000 khách trưa rồi 10 khách khuya | 115–131 (114–128) | 47–52 (47–54) | khách khuya 49–61 (53–55) |
| `ngay-500` | như trên | **24 (24)** | **105–106 (106–115)** | **khách khuya 544–555 (551–552); 43 khách trưa cuối cùng cũng đợi hơn 400** |
| `nhap-0`, `nhap-5`, `nhap-100` | 200 đơn, đợi xong đơn này mới gửi đơn kế | 200 cả ba (200) | | xong sau 9,0 / 10,1 / **29,3** giây (8,9 / 10,0 / 29,3) |
| `nhap-mot-luot` | 200 đơn, gửi hết rồi mới đợi, mặc định | **3 (3)** | | xong sau 0,05 giây (0,05) |
| `quyen-1` | 1.000 khách/giây, đợi 100 ms, nén zstd | 14, 14 túi (14–15) | | 36,7 KB (36,7–37,1) |
| `quyen-12-khong-key` | như trên, 12 quyển | 14, 24–26 túi (như nhau) | | 39,2–39,8 KB (39,5–40,2) |
| `quyen-12-theo-khach` | như trên, key là mã khách | **10, 120 túi** (như nhau) | | **84,5–84,7 KB** (như nhau) |

Đổ 20.000 đơn một lượt, đường xa:

| Buổi | Chuyến | Byte trên đường | Xong sau |
| --- | --- | --- | --- |
| `so-khong-nen` (mặc định) | 272 (272) | 4,44 MB (4,44) | 2,4–2,5 (2,4–2,6) giây |
| `so-gzip` | 269–274 (260–273) | 0,71 (0,70–0,71) | 2,3–2,5 (2,5–2,6) |
| `so-lz4` | 275–278 (270–273) | 1,08 (1,08) | 2,5–2,6 (2,5–2,6) |
| `so-zstd` | 275–278 (273–275) | 0,72 (0,72) | 2,5–2,6 (2,5) |
| `so-tui-128` | **34 (34)** | 4,43 (4,43) | **0,31–0,32 (0,38–0,41)** |
| `so-ca-hai` (túi 128 KB + zstd) | 35 (35) | 0,59 (0,59–0,60) | 0,32–0,36 (0,35–0,38) |

Nén khi mỗi chuyến chỉ có một đơn hoặc một ảnh, byte so với không nén (hai lần chạy giống nhau tới từng byte): đơn thường gzip −5,3%, lz4 **+2,1%**, zstd −7,4%; lời nhắn ngắn gzip **+7,9%**, lz4 **+5,6%**, zstd **+4,3%**; ảnh JPEG −1,6%, −0,7%, +0,0%.

`mo-cua-*`: cùng bài đo mười khách, làm lúc ứng dụng vừa mở và làm lại lần nữa. Đợi 0: 60–64 rồi 44 ms (67–74 rồi 45–48). Đợi 10: 72–73 rồi 55–58 (73–78 rồi 55–59). Đo 0 trước rồi 10 sau thì 10 "thắng" cả sáu lần; đo cả hai lúc đã chạy thì 0 thắng cả sáu lần.

Bằng chứng ghi vào `artifacts/trips.json`; lượt dùng trong bài nằm ở `videos/10-wait-for-the-next/trips.json`. `content/reviews/10/v1/numbers.py` đếm lại từ sự kiện.

Điều kiện thí nghiệm:

- Mặc định, đọc từ log của client: `linger.ms=5`, `batch.size=16384`, `compression.type=none`, `max.in.flight.requests.per.connection=5`, `acks=-1` (all), `enable.idempotence=true`, `buffer.memory` 32 MB, `max.request.size` 1 MB. Mức nén mặc định: gzip -1, lz4 9, zstd 3.
- Mỗi lượt đo một topic mới, một bản sao, một quyển (trừ `quyen-12-*`). Trước khi đo, ứng dụng đã hỏi đường tới quyển và gửi mười đơn thử vào topic khác (trừ `mo-cua-*`).
- Đợi tính từ giờ khách bấm theo lịch tới lúc future xong, kể cả khi vòng gửi bị trễ nhịp. Khách tới đều; ngoài đời không đều như vậy.
- Đơn khoảng 215 byte JSON do máy sinh theo số thứ tự, hai lần chạy giống nhau từng byte. Chữ lặp nhiều nên nén tốt; đơn thật nén được bao nhiêu phải đo lại. Ảnh là JPEG 320×240 do Java vẽ, có hạt nhiễu.
- Byte là nguyên gói Produce, không kể lời đáp và đầu gói TCP/IP.
- CPU trong JSON là luồng gọi `send` cộng luồng gửi của producer, không gồm proxy và Kafka; dao động lớn.
- Máy chạy nhiều việc khác. Thời gian chỉ để so trong cùng một lần chạy. Hai container giới hạn 2,5 và 1,5 lõi.
- Lần chạy 1 có một lần gửi bị trả `NOT_LEADER_OR_FOLLOWER` ở topic làm nóng của `quyen-12-theo-khach`, client tự gửi lại, trước khi đo.
- Chưa thử: nhiều broker, đường hẹp (giới hạn băng thông), nhiều ứng dụng cùng gửi, tải của broker, tải kéo dài nhiều phút.
