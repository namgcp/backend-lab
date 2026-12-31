# Bài 07 — ai đang cầm quyển nào?

Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, kafka-clients 4.4.0, broker Kafka 4.4.0, một broker. Chỉ cần Docker và Make:

```sh
make rebalance
```

Mất khoảng năm phút (lần đầu lâu hơn vì tải thư viện). Mỗi buổi một topic, một group riêng, nên vài buổi chạy song song (tối đa bảy bếp cùng lúc). Mỗi bếp là một tiến trình Spring Boot: `1-son`, `2-khoa`, `2-khoa-lai` (tiến trình Khoa mở lại), `3-moi`.

"Cúp điện" là SIGKILL, "tắt đàng hoàng" là SIGTERM, "đứng hình" là SIGSTOP 12 giây rồi SIGCONT. "Quyển nằm không" là khoảng dài nhất giữa hai lần có người bắt đầu một đơn của quyển đó, sau mốc sự cố.

Số giây ghi lượt 1, trong ngoặc là lượt 2.

**Bếp biến mất** (hai quyển, hai bếp, mỗi giây một đơn cho mỗi quyển)

| Buổi | Cấu hình (`settings/`) | Quyển của Khoa nằm không | Quyển của anh Sơn nằm không |
| --- | --- | --- | --- |
| `chet-khong-mo-lai` | mặc định | 46,6 (46,5) | 4,3 (4,3) [1] |
| `chet-roi-mo-lai` | mặc định | 45,2 (45,2) | **41,9 (41,9)** |
| `chet-roi-mo-lai-hop-tac` | `CooperativeStickyAssignor` | 45,2 (45,2) | 1,1 (1,2) |
| `bang-ten-mo-lai` | `group.instance.id` | 3,0 (3,0) | 1,1 (1,1) |
| `bang-ten-nghi` | `group.instance.id`, SIGTERM, không quay lại | 46,5 (47,0) | 4,3 (4,8) [1] |
| `tat-dang-hoang` | mặc định, SIGTERM | 1,7 (1,6) | 1,1 (1,1) |
| `chet-sau-giay` | `session.timeout.ms=6000` | 7,6 (7,6) | 1,6 (1,6) |

[1] Không phải anh Sơn bị ngừng: nhóm chỉ đòi sổ anh 0,1–0,4 giây, phần còn lại là anh dọn đống đơn dồn của Khoa trước.

Một quyển, một bếp, cấu hình mặc định, SIGKILL rồi mở lại:

| Buổi | Mở lại sau | Đợi từ lúc mở lại | Từ lúc cúp điện |
| --- | --- | --- | --- |
| `mo-lai-mot-minh` | liền | 44,6 (44,9) | 44,6 (44,9) |
| `mo-lai-sau-20-giay` | 20 giây | 24,6 (24,6) | 44,6 (44,6) |

Hạn 45 giây đếm từ lần cuối Kafka nghe tin bếp cũ, không phải từ lúc bếp mới mở. `mo-lai-sau-20-giay` thêm sau, chạy riêng hai lần bằng `make rebalance ONLY=mo-lai-sau-20-giay`; bằng chứng ở `videos/07-who-holds-the-book/late-reopen.json`. Lượt chạy trọn cả 19 buổi sau đó cũng đạt.

| Buổi | `session.timeout.ms` | Đứng hình 12 giây giữa đơn | Đơn dở nấu mấy lần |
| --- | --- | --- | --- |
| `dung-hinh-6` | 6000 | anh Sơn được giao sổ sau 5,1 (4,6) giây | 2 (2) |
| `dung-hinh-45` | 45000 | không ai đổi sổ | 1 (1) |

**Nấu quá lâu** (`max.poll.interval.ms` = 10 giây trừ khi ghi khác)

| Buổi | Việc | Kết quả |
| --- | --- | --- |
| `don-lau` | mẻ năm đơn có một đơn nấu 15 giây; nhìn 75 giây | đơn đó bắt đầu 8 lần, xong 6 lần, dải chưa qua; 7 lần rời nhóm, 6 lần commit bị từ chối; hai lượt như nhau |
| `don-lau-noi-gio` | như trên, giới hạn 30 giây | mỗi đơn một lần |
| `me-muoi` | mười đơn 1,5 giây, mẻ 10; nhìn 45 giây | mỗi đơn xong 3–5 lần, chưa lưu được vị trí nào |
| `me-muoi-record` | như trên, AckMode RECORD | đơn 7 nấu hai lần, rồi đi hết |
| `me-ba` | như trên, `max.poll.records=3` | mỗi đơn một lần |

**Thêm người** (ba quyển; Khoa đang dở một đơn 15 giây thì người thứ ba vào)

| Buổi | Assignor | Hai quyển của anh Sơn nằm không | Người mới đợi | Chia lại |
| --- | --- | --- | --- | --- |
| `them-nguoi` | mặc định, `range` | 10,9 và 10,8 (10,9 và 10,8) | 15,0 (15,0) | Sơn 0,1→0; Khoa 2→1; mới 2 |
| `them-nguoi-hop-tac` | cooperative-sticky | 0,7 và 3,3 (0,7 và 3,5) | 18,0 (18,2) | Sơn 0,1→0; Khoa giữ 2; mới 1 |

`them-tay`: một ứng dụng, ba quyển, `concurrency` 1, 3, 4 cho 1, 3, 4 thành viên; số thành viên có sổ là 1, 3, 3.

Bằng chứng ghi vào `artifacts/rebalance.json`; lượt dùng trong bài nằm ở `videos/07-who-holds-the-book/rebalance.json`. `content/reviews/07/v1/numbers.py` đếm lại từ sự kiện.

Điều kiện thí nghiệm:

- Group protocol `classic` (mặc định của client bản này). Chưa chạy `group.protocol=consumer`.
- Assignor mặc định là danh sách `[RangeAssignor, CooperativeStickyAssignor]`; Kafka báo nhóm dùng `range`, tức kiểu trả hết sổ rồi chia lại. Buổi `-hop-tac` khai một mình `CooperativeStickyAssignor`.
- AckMode BATCH, `enable.auto.commit=false`, `syncCommits=true`, record listener, `max.poll.records=10`, concurrency 1, trừ buổi ghi khác. Không khai error handler.
- Mặc định của client: `session.timeout.ms=45000`, `heartbeat.interval.ms=3000`, `max.poll.interval.ms=300000`. Buổi nào đổi thì ghi trong `settings/`. Giá trị có hiệu lực nằm ở sự kiện `CONFIG`.
- Broker đặt `group.initial.rebalance.delay.ms=0` (mặc định 3000) để khỏi lẫn vào số đo.
- Đơn thường nấu 100 ms bằng `Thread.sleep`. `max.poll.interval.ms` rút từ 5 phút còn 10 giây ở các buổi nấu lâu.
- `HEARTBEAT` lấy từ log mức DEBUG của client; `SAID` là câu client tự nói khi vào, rời nhóm; `GROUP` là danh sách nhóm do broker trả lời, hỏi mỗi 0,25 giây, chỉ ghi khi đổi.
- Buổi `don-lau`, `me-muoi` không tự dừng: nhìn 75 và 45 giây rồi tắt ngang.
- Mọi bếp, bộ tạo đơn và phần đo chạy chung một container nên chung một đồng hồ. Container này giới hạn 2,5 lõi; đừng rút kết luận về tốc độ.
