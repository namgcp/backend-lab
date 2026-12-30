# Bài 08 — chỗ nào mất, chỗ nào lặp, đơn dồn thì dọn sao?

Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, kafka-clients 4.4.0, broker Kafka 4.4.0, một broker. Chỉ cần Docker và Make:

```sh
make crash
```

Mất khoảng ba tới bốn phút (lần đầu lâu hơn vì tải thư viện). Chạy một buổi: `make crash ONLY=so-ghi-truoc`. Mỗi buổi một topic, một group riêng, nên vài buổi chạy song song (tối đa bảy bếp cùng lúc). Mỗi bếp là một tiến trình Spring Boot. "Cúp điện" là SIGKILL.

Hai lượt cho cùng kết quả đếm đơn. Số giây ghi lượt 1, trong ngoặc là lượt 2.

**Bản đồ điểm chết.** 16 đơn chờ sẵn, bếp chết ở đúng một điểm của đơn 16, bốn đơn nữa tới lúc tắt, mở lại. Đếm phần ăn trên "bàn": một tệp nằm ngoài bếp và ngoài Kafka.

| Chết lúc | Bưng rồi mới báo (AckMode RECORD) | Báo rồi mới nấu (MANUAL_IMMEDIATE) |
| --- | --- | --- |
| vừa cầm đơn | sạch | sạch |
| báo rồi, chưa nấu | (không có điểm này) | **đơn 16 mất** |
| đang nấu | sạch, nấu lại từ đầu | **đơn 16 mất** |
| bưng ra rồi | **đơn 16 hai phần** (chưa báo) | sạch |
| bưng và báo xong | sạch | (trùng dòng trên) |

Tên buổi: `sau-…` và `truoc-…`.

**Khử lặp theo mã đơn.** AckMode mặc định (BATCH), chết ở đơn 16 khi đã lưu 10, nên đơn 11–16 tới lại.

| Buổi | Cách làm | Chết lúc | Kết quả |
| --- | --- | --- | --- |
| `so-khong` | không khử lặp | bưng rồi | 11–16 hai phần |
| `so-co` | bưng, rồi ghi sổ "đã bưng" | ghi xong | ai cũng một phần, bỏ qua 6 đơn |
| `so-bung-truoc` | như trên | giữa bưng và ghi | 16 hai phần |
| `so-ghi-truoc` | ghi sổ, rồi mới bưng | giữa ghi và bưng | **16 không có gì**, dù Kafka đã giao lại |
| `ke-truoc-khi-dat` | đặt vào ô mang số đơn | trước khi đặt | ai cũng một phần |
| `ke-dat-roi` | như trên | đặt rồi | ai cũng một phần |

**Lag và thời gian đợi.** Mỗi quyển một bếp.

| Buổi | Quyển 0 | Quyển 1 |
| --- | --- | --- |
| `cung-lag` | 20 đơn 0,1 giây: đợi lâu nhất 2,1 (2,1) | 20 đơn 1 giây: 20,1 (20,1) |
| `tram-voi-ba` | 100 đơn 0,08 giây: 9,7 (8,3) | 3 đơn, đơn đầu 20 giây: **20,7 (20,2)** |

**Tắt rồi mở** (`tat-roi-mo`): một quyển, bốn khách mỗi giây, mỗi đơn 0,15 giây, cấu hình mặc định. 45,2 (45,2) giây không ai cầm sổ, lag 181 (181). Có sổ rồi, thêm 86,7 (70,9) giây mới hết dồn. Khách đầu tiên tới sau khi bếp có sổ vẫn đợi 30,5 (28,2) giây.

**Gọi thêm người.** 150 đơn tới một lượt, mỗi đơn 0,2 giây, ba quyển.

| Buổi | 1 người | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| `don-deu`: chia đều ba quyển | 32,2 (30,5) | 21,6 (20,3) | 10,6 (10,1) | 11,2 (10,2), một người không có sổ |
| `mot-khach`: mọi đơn cùng một key | 32,1 (30,4) | | 31,2 (30,4) | |
| `chung-lo`: mọi bếp chung một lò | 31,0 (30,3) | | 30,2 (30,2) | |

Ở `chung-lo`, một đơn từ lúc bắt tay tới lúc bưng tăng từ khoảng 0,2 lên 0,59 (0,58) giây.

`khach-don-hon-tay`: ba quyển, mười hai khách mỗi giây, một người bưng được 6,0 (6,5) phần mỗi giây. Sau 20 giây lag 127 (115). Gọi thêm hai người; lúc cả ba yên vị lag đã lên cao nhất 224 (167), rồi 32,1 (20,9) giây sau thì hết dồn.

Bằng chứng ghi vào `artifacts/crash.json`; lượt dùng trong bài nằm ở `videos/08-lost-or-twice/crash.json`. `content/reviews/08/v1/numbers.py` đếm lại từ sự kiện.

Điều kiện thí nghiệm:

- Group protocol `classic`; assignor mặc định `[RangeAssignor, CooperativeStickyAssignor]`, Kafka báo dùng `range`; `enable.auto.commit=false`, `syncCommits=true`, `max.poll.records=10`, concurrency 1, record listener.
- AckMode BATCH (mặc định), trừ `sau-…` (RECORD) và `truoc-…` (MANUAL_IMMEDIATE, báo trước khi nấu). `session.timeout.ms` rút còn 6 giây ở các buổi có điểm chết; `tat-roi-mo` và các buổi đống đơn để mặc định 45 giây. Giá trị có hiệu lực nằm ở sự kiện `CONFIG`, `CONTAINER`.
- Điểm chết: listener ghi sự kiện `POINT` rồi đứng im tại đúng chỗ đó, bộ điều khiển gửi SIGKILL. Riêng `sau-bao-roi`: đợi broker trả lời đã lưu vị trí 16 rồi giết.
- Nấu là `Thread.sleep`. Lò chung là một khóa tệp mà mọi tiến trình phải giành, mỗi lúc chỉ một.
- Bàn, sổ "đã bưng", kệ có ô đánh số đều là tệp. Tệp sống qua SIGKILL; chưa thử mất điện cả máy. Chưa thử hai bếp cùng xử lý một mã đơn một lúc.
- Lag = cuối quyển trừ vị trí nhóm đã lưu, hỏi bằng `AdminClient` mỗi 0,25 giây. "Hết dồn" là đơn đầu tiên, gửi sau mốc, ra bàn trong vòng một giây.
- Mọi bếp, bộ tạo đơn và phần đo chạy chung một container (2,5 lõi) nên chung một đồng hồ. Hai lượt lệch nhau chủ yếu vì máy bận; đừng rút kết luận về tốc độ.
