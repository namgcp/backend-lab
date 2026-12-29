# Kafka từ cơ bản đến vận hành — lộ trình v3 được giữ làm tư liệu

**Đang chuyển định dạng:** người dùng yêu cầu video khoảng 15 phút và làm lại từ tập 01. Lộ trình v4 trong `LONGFORM-PLAN.json` đang chờ duyệt trên trang HTML; đề xuất 24 bài gộp đủ các chủ đề bên dưới. Các trạng thái duyệt v3 trong tài liệu này chỉ áp dụng cho bản ngắn cũ.

**Source mới chỉ dùng Java/Spring Boot/Spring for Apache Kafka**, theo yêu cầu người dùng. Phần baseline Python/librdkafka và các ghi chú v3 bên dưới được giữ làm lịch sử, không áp dụng cho lab hoặc kết luận của bài dài mới.

Trạng thái hiện tại: **master plan v3 đã được duyệt cho chặng 1 (tập 01–11); chặng 2–6 mới duyệt khung** (ngày 2026-12-27). Chi tiết chặng 2–6 cần duyệt lại trước khi soạn nội dung. Chỉ đi vào nội dung chi tiết từng tập sau khi có duyệt master plan; chỉ tạo giọng/dựng video sau khi người dùng duyệt content tập tương ứng. Xem [quy trình duyệt](APPROVAL-WORKFLOW.md).

## Mục tiêu và phạm vi

Xây một chuỗi video ngắn nối tiếp thành giáo trình: khái niệm → thành phần → cơ chế → cấu hình → thay đổi cấu hình và quan sát → hệ thống nhiều thành phần → kiến trúc → vận hành và con người.

Đây là đề cương sản xuất 45 tập, có thể tách/ghép sau khi thử kịch bản. Danh sách dưới đây là kế hoạch; chưa có source hay video cho toàn bộ các tập. Hiện có một bản thử về trừ tiền lặp, dùng làm tư liệu cho tập 31–32.

Mỗi tập tập trung một câu hỏi. Mục tiêu thời lượng ban đầu khoảng 60–90 giây; nếu không đủ để giải thích đúng thì tách thành hai tập có đánh số. Thí nghiệm đầy đủ và hướng dẫn chạy nằm trong source đi kèm, video chọn phần bằng chứng dễ quan sát nhất.

## Các chặng

| Chặng | Tập | Người xem đạt được gì? |
| --- | --- | --- |
| 1. Nền tảng | 01–11 | Chạy được ví dụ, nhận biết thành phần, giải thích đường đi, vị trí và thứ tự của dữ liệu |
| 2. Consumer: vị trí đọc và lỗi | 12–19 | Biết cấu hình ở đâu; giải thích commit, rebalance, crash và lag của consumer |
| 3. Producer và lưu trữ | 20–24 | Thay đổi một biến ở producer hoặc topic, đo và giải thích kết quả trong điều kiện cụ thể |
| 4. Cụm Kafka và độ bền | 25–30 | Hiểu bản sao, vai trò broker và điều kiện của các đảm bảo |
| 5. Kết hợp hệ thống | 31–40 | Tích hợp DB, chống lặp, hiểu phạm vi transaction, outbox, đổi schema, retry và phát lại |
| 6. Kiến trúc, vận hành và con người | 41–45 | Ra quyết định theo yêu cầu, bảo vệ, quan sát hệ thống và thiết kế can thiệp có kiểm soát |

## Thứ tự từng tập

Số tập thể hiện thứ tự học. Cột “Cần biết” chỉ ra kiến thức trực tiếp cần nhắc lại; các tập trước vẫn là nền tảng chung. Cột “Tập v1” chỉ để đối chiếu với bản trước. Thí nghiệm của từng tập nằm trong [danh mục POC](POC-CATALOG.md); đó là thiết kế cần xây, không phải kết quả đã kiểm chứng.

| Tập | Tiêu đề dự kiến | Tập v1 | Cần biết |
| --- | --- | --- | --- |
| 01 | Kafka là gì? Dữ liệu đi từ nơi gửi đến nơi nhận như thế nào? | 01 | Không yêu cầu kiến thức Kafka |
| 02 | Tự chạy Kafka local và đọc cấu hình tối thiểu | 04 | 01 |
| 03 | Producer, broker, consumer: mỗi bên làm việc gì? | 03 | 01–02 |
| 04 | Một record Kafka chứa những gì? Topic là gì? | 02 | 02–03 |
| 05 | Partition là gì? | 06 | 04 |
| 06 | Offset là gì? | 05 | 04–05 |
| 07 | Key liên quan thế nào đến partition? | 07 | 04–06 |
| 08 | Kafka giữ thứ tự message đến đâu? | mới | 05–07 |
| 09 | Kafka lưu dữ liệu để đọc lại như thế nào? | 10 | 05–06 |
| 10 | Consumer group là gì? | 08 | 03, 05–06, 09 |
| 11 | Thêm consumer thì phân công đọc thay đổi thế nào? | 09 | 05, 10 |
| 12 | Config Kafka nằm ở đâu? Giá trị nào thực sự được dùng? | 11 | 02–04 |
| 13 | Commit offset là lưu điều gì? | 13 | 06, 10 |
| 14 | enable.auto.commit thay đổi việc lưu offset thế nào? | 14 | 12–13 |
| 15 | auto.offset.reset được dùng khi nào? | 12 | 10, 12–13 |
| 16 | Rebalance diễn ra như thế nào? | 28 | 11, 13 |
| 17 | max.poll.interval.ms: điều gì xảy ra khi xử lý quá lâu? | 19 | 12–13, 16 |
| 18 | Consumer crash: đọc, xử lý và commit có những cửa sổ lỗi nào? | 30 | 13–14, 16 |
| 19 | Consumer lag là gì? Khi nào nên tăng consumer? | 29 | 06, 11, 13, 16 |
| 20 | Producer retry và timeout: gửi không thành công được báo ra sao? | 18 | 03, 12 |
| 21 | linger.ms và batch.size: gom message rồi đo | 15, 16 | 12, 20 |
| 22 | compression.type: nén dữ liệu để đổi lấy điều gì? | 17 | 21 |
| 23 | Segment và retention.ms: dữ liệu cũ bị dọn khi nào? | 20, 21 | 09, 12 |
| 24 | Log compaction: khi nào Kafka chỉ giữ giá trị mới nhất của mỗi key? | mới | 07, 09, 23 |
| 25 | Từ một broker đến một cụm ba broker | 22 | 02–03, 05, 12 |
| 26 | Leader, follower và ISR là gì? | 23 | 25 |
| 27 | acks: producer đang chờ xác nhận của ai? | 24 | 20, 25–26 |
| 28 | min.insync.replicas thay đổi điều kiện nhận ghi thế nào? | 25 | 26–27 |
| 29 | Một broker chết: dữ liệu và việc đọc/ghi ra sao? | 26 | 25–28 |
| 30 | Producer idempotence giải quyết việc gửi lặp nào? | 27 | 08, 20, 27, 29 |
| 31 | Kafka + database: vì sao một yêu cầu có thể trừ tiền hai lần? | 31 | 13, 18; nhắc ngắn DB transaction trong tập |
| 32 | Chống trừ tiền lặp bằng khóa nghiệp vụ và DB transaction | 32 | 31 |
| 33 | Ghi database và phát event: có thể lệch nhau ở đâu? | 33 | 20, 31–32 |
| 34 | Kafka transaction bao trùm những thao tác nào? | 38 | 13, 18, 30, 33 |
| 35 | Transactional outbox: lưu nghiệp vụ và ý định phát event | 34 | 33–34 |
| 36 | Outbox relay: khi phát thành công nhưng chưa đánh dấu đã gửi | 35 | 30, 32, 35 |
| 37 | Đổi cấu trúc message mà không làm hỏng consumer cũ | mới | 04, 09, 18 |
| 38 | Retry khi xử lý lỗi: thử lại ở đâu, bao nhiêu lần? | 36 | 08, 17–18, 32 |
| 39 | Dead-letter topic: tách record không thể xử lý | 36 | 37–38 |
| 40 | Đưa dữ liệu trở lại luồng xử lý một cách có kiểm soát | 37 | 09, 32, 39 |
| 41 | Một hệ thống đơn hàng cần Kafka ở chỗ nào? | 39 | 08, 10, 32, 35–36 |
| 42 | Đo tải rồi chọn partition và số consumer | 40 | 07–08, 11, 19, 21, 25 |
| 43 | Bảo mật cơ bản: ai được kết nối, ai được đọc và ghi? | mới | 02, 10, 12 |
| 44 | Theo dõi hệ thống: metric nào dẫn đến hành động nào? | 41 | 16, 19, 29, 39, 42 |
| 45 | Khi tự động hóa cần chuyển sang con người | 42 | 31–32, 39–41, 44 |

## Ngoài phạm vi

Chuỗi này không dạy Kafka Connect, Kafka Streams, CDC, nâng cấp cụm hay di chuyển partition giữa các broker. Khi một tập chạm tới, chỉ nhắc tên và dẫn tài liệu; có thể làm thành chuỗi riêng sau.

## Thay đổi so với v2

- Thiết kế lại POC của cả 45 tập với nhiều kiểu thí nghiệm và bối cảnh hơn, mỗi tập có thêm phần thử thêm trong source. Số tập, tiêu đề và thứ tự không đổi.

## Thay đổi của v2 so với v1

- Đổi thứ tự để không dùng khái niệm trước khi dạy: chạy local lên tập 02, partition trước offset, commit trước `auto.offset.reset`, rebalance trước `max.poll.interval.ms`, Kafka transaction trước outbox.
- Thêm bốn tập: thứ tự message (08), log compaction (24), đổi cấu trúc message (37), bảo mật cơ bản (43).
- Gộp `batch.size` với `linger.ms` (21), segment với retention (23). Tách retry (38) khỏi dead-letter topic (39).
- Chia phần cấu hình theo phía consumer và phía producer/lưu trữ.

## Cách nối các tập thành một chuỗi

- Chặng 1 chủ yếu dùng một bối cảnh giao đồ ăn để người mới dễ theo. Các chặng sau đổi bối cảnh theo cơ chế cần minh họa, nhưng dùng lại bộ công cụ chung và record luôn có mã nhận diện.
- Mở đầu bằng một câu nối từ tập trước; nhắc đủ khái niệm để tập vẫn dễ theo dõi.
- Cuối tập trả lời câu hỏi chính, rồi nêu một câu hỏi còn mở mà tập sau giải quyết.
- Ví dụ: tập 05 chia topic thành partition → tập 06 chỉ ra vị trí record trong từng partition → tập 07 hỏi key đưa record vào partition nào → tập 08 dùng cả ba để giải thích thứ tự.
- Đánh số trong tiêu đề và file sản xuất. Tên playlist, mô tả và mẫu liên kết nằm trong `PLAYLIST.md`.
- Mỗi tập trỏ tới đúng source/snapshot hoặc script và cấu hình của tập đó. Khi làm lại source chung, phải giữ khả năng tái hiện tập đã phát hành.

## Môi trường và độ đúng kỹ thuật

Baseline dự kiến: Kafka 4.4.0, Python, confluent-kafka 2.12.0. POC trừ tiền đang dùng Kafka 4.1.0, nhánh không còn trong danh sách được hỗ trợ trên trang tải của Apache (kiểm tra ngày 2026-12-27); cần chạy lại POC này trên baseline mới trước khi dùng cho tập 31–32. Khi xây POC tập 01, kiểm tra lại tương thích và bản client phù hợp rồi mới ghim; ghi thêm phiên bản librdkafka thực tế. PostgreSQL chỉ đưa vào khi học tích hợp DB. Chặng nhiều broker có môi trường riêng, không thay đổi ngầm topology của chặng đầu.

Cả chuỗi dùng group protocol `classic`, đặt tường minh trong config, vì đây là mặc định của librdkafka 2.12 và khớp POC hiện có. Tập 16 nhắc rằng có protocol `consumer` mới; với protocol đó, `session.timeout.ms` và `heartbeat.interval.ms` phía client không dùng được.

Tài liệu Java client và client dựa trên librdkafka có thể khác tên config, giá trị mặc định và cách quản lý offset. Mỗi thí nghiệm phải đối chiếu tài liệu của đúng client/version; không chép mặc định Java sang Python. Giá trị mặc định và giá trị có hiệu lực phải được xác minh khi xây POC. Các mức tải, ngưỡng và kết luận định lượng chỉ được công bố sau khi chạy.

Những điểm đã đối chiếu tài liệu và cần giữ khi thiết kế POC:

- `enable.idempotence` mặc định bật ở Java client, tắt ở librdkafka.
- `batch.size` mặc định 16.384 byte ở Java client, 1.000.000 byte ở librdkafka. Tải thấp có thể không cho thấy tác dụng của việc đổi config này.
- `segment.bytes` ở Kafka 4.1 nhỏ nhất là 1 MiB; dùng đủ dữ liệu hoặc `segment.ms`. Kiểm tra lại giới hạn ở version được ghim.

Các nguồn nền tảng đã tham khảo để lập đề cương: [Kafka design](https://kafka.apache.org/41/design/design/), [producer configuration](https://kafka.apache.org/41/configuration/producer-configs/), [consumer configuration](https://kafka.apache.org/41/configuration/consumer-configs/), [topic configuration](https://kafka.apache.org/41/configuration/topic-configs/). Đây là tài liệu của nhánh 4.1, không phải baseline dự kiến; phải đối chiếu lại với tài liệu 4.4 khi xây từng POC.

## Tư liệu hiện có

[POC và video thử trừ tiền lặp](../../episodes/001-kafka-double-charge/README.md) đã có hai nhánh lỗi/sửa và kiểm tra thực tế. Đặt làm tư liệu tập 31–32; cần viết lại phần nối kiến thức và chia nội dung trước khi phát hành theo playlist. Tên thư mục cũ không quyết định số thứ tự mới.

Chưa tạo playlist hay đăng video lên YouTube. Lộ trình, tên và mô tả hiện là tài liệu chuẩn bị tại máy.
