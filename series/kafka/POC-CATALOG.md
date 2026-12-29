# Danh mục POC

**Tư liệu lộ trình ngắn v3.** Đang đề xuất gộp các chủ đề vào bài học khoảng 15 phút trong `LONGFORM-PLAN.json`. Bảng dưới là nguồn thiết kế thí nghiệm để tái sử dụng; không phải kế hoạch sản xuất bài dài đã được duyệt. Mỗi bài dài phải xác minh lại lab, bằng chứng và cách ghép trước khi chốt nội dung.

Source của bài dài mới chỉ dùng Java/Spring Boot/Spring for Apache Kafka. Mọi lab dùng lại ý tưởng bên dưới phải triển khai và chạy lại bằng Spring; offset, acknowledgment, retry và transaction phải được đối chiếu theo đúng Kafka Java client và Spring container đã ghim.

Thiết kế thí nghiệm cho 45 tập, thuộc **master plan v3: chặng 1 đã duyệt, chặng 2–6 mới duyệt khung**. Đây là kế hoạch, chưa phải kết quả đã chạy; riêng tập 31–32 có POC làm tư liệu. Thứ tự học và kiến thức cần có nằm trong [ROADMAP.md](ROADMAP.md).

## Cách đọc

- **Lên video:** một thí nghiệm chính, một bằng chứng dễ thấy, vừa 60–90 giây.
- **Thử thêm:** biến thể trong source cho người muốn đào sâu. Không bắt buộc xong hết mới phát hành tập.
- **Hình ảnh:** cách trình bày bằng chứng, dựng từ log hoặc số liệu của lần chạy thật.

## Các kiểu thí nghiệm

| Kiểu | Người xem thấy gì? | Số tập |
| --- | --- | --- |
| Quan sát | Chạy và nhìn thẳng vào dữ liệu thật | 7 |
| Dự đoán | Người xem đoán trước, rồi chạy để đối chiếu | 4 |
| So sánh | Hai cách làm cạnh nhau, chỉ khác một biến | 7 |
| Đo | Vẽ biểu đồ từ số liệu thật | 4 |
| Phá rồi xem | Gây lỗi có kiểm soát và ghi hậu quả | 14 |
| Sửa lỗi | Chạy lại đúng lỗi cũ với bản sửa | 2 |
| Truy tìm | Đi từ triệu chứng đến nguyên nhân | 2 |
| Tự dựng | Dựng môi trường hoặc công cụ dùng được | 3 |
| Ra quyết định | So các phương án theo cùng yêu cầu | 1 |
| Diễn tập | Người và hệ thống cùng xử lý một sự cố | 1 |

## Bộ công cụ dùng chung

Bối cảnh thay đổi nhưng phần nền dùng lại, để công sức dồn vào thí nghiệm:

- **Bộ sinh dữ liệu** có seed: cùng seed cho cùng dữ liệu; mỗi bối cảnh chỉ thêm mẫu record riêng.
- **Bộ gây lỗi:** kill tiến trình, dừng container, ngắt mạng, làm chậm hoặc chặn phản hồi.
- **Bộ ghi bằng chứng:** log JSON có cấu trúc, lưu theo mã lần chạy.
- **Bộ hiển thị:** bảng partition, timeline và biểu đồ đọc từ bằng chứng đã lưu.
- **Ba môi trường:** một broker; ba broker; một broker kèm PostgreSQL. Tập bảo mật có môi trường riêng.

Chỉ xây từng phần khi có tập cần dùng, không dựng trước cả bộ.

## Chặng 1. Nền tảng

| Tập | Chủ đề | Kiểu | Bối cảnh | Lên video | Thử thêm trong source | Hình ảnh |
| --- | --- | --- | --- | --- | --- | --- |
| 01 | Kafka là gì? Dữ liệu đi từ nơi gửi đến nơi nhận như thế nào? | Quan sát | Giao đồ ăn | Đặt một món, bếp nhận được đúng đơn đó; cùng mã đơn hiện ở hai đầu. | Tắt bếp, đặt thêm đơn, bật lại xem đơn có còn không. | Hai cửa sổ đặt món và bếp |
| 02 | Tự chạy Kafka local và đọc cấu hình tối thiểu | Tự dựng | Giao đồ ăn | Từ máy sạch, chạy compose rồi gửi và nhận đơn đầu tiên. | Cố ý dùng sai địa chỉ kết nối; so client chạy trong container với client chạy trên máy. | Terminal, sơ đồ địa chỉ |
| 03 | Producer, broker, consumer: mỗi bên làm việc gì? | Phá rồi xem | Giao đồ ăn | Lần lượt tắt producer, consumer, broker; ghi phần nào dừng, phần nào vẫn chạy. | Đổi thứ tự khởi động và xem client tự kết nối lại. | Sơ đồ ba khối đổi trạng thái theo log |
| 04 | Một record Kafka chứa những gì? Topic là gì? | Quan sát | Giao đồ ăn | Gửi đơn hàng và vị trí tài xế vào hai topic; mở từng record để xem key, value, timestamp, header. | Gửi value là text, JSON và byte ảnh nhỏ để thấy broker không cần hiểu nội dung. | Thẻ record tách từng trường |
| 05 | Partition là gì? | Dự đoán | Giao đồ ăn | Đoán 12 đơn sẽ nằm ở đâu khi topic có 1 và 3 partition, rồi chạy để đối chiếu. | Đổi số partition và lượng đơn; so độ đều của phân bố. | Bảng các cột partition được lấp dần |
| 06 | Offset là gì? | Quan sát | Giao đồ ăn | Tìm một đơn bằng topic, partition, offset; cho thấy hai partition cùng có offset 0. | Đọc đúng một record theo tọa độ do người xem nhập. | Bản đồ tọa độ record |
| 07 | Key liên quan thế nào đến partition? | So sánh | Giao đồ ăn | Dùng mã đơn làm key, rồi dùng mã quán làm key; so nơi record rơi vào. | Tạo một quán quá đông để thấy partition nóng; so partitioner mặc định của librdkafka với murmur2. | Biểu đồ cột theo partition |
| 08 | Kafka giữ thứ tự message đến đâu? | Phá rồi xem | Giao đồ ăn | Đơn đi qua đặt → nấu → giao. Không có key, màn hình có thể hiện “đã giao” trước “đang nấu”; có key thì đúng thứ tự trong partition. | Tăng số partition giữa chừng và tìm mã đơn đổi chỗ. | Dòng trạng thái đơn, đánh dấu chỗ sai |
| 09 | Kafka lưu dữ liệu để đọc lại như thế nào? | Quan sát | Camera hành trình | Đọc hết lịch sử vị trí xe, rồi tua về đầu để phát lại đúng hành trình. | Tua đến một thời điểm; mở thư mục log để xem file segment. | Bản đồ xe chạy lại |
| 10 | Consumer group là gì? | So sánh | Giao đồ ăn | Cùng một đơn, nhóm bếp và nhóm thống kê đều nhận; mỗi nhóm có vị trí đọc riêng. | Thêm nhóm thứ ba vào sau và đọc lại từ đầu. | Hai màn hình nhận cùng dữ liệu |
| 11 | Thêm consumer thì phân công đọc thay đổi thế nào? | Dự đoán | Quầy soát vé | 3 partition, tăng từ 1 đến 4 nhân viên soát vé; đoán ai sẽ không có việc. | Lặp lại với 6 partition; để hai nhóm cùng chạy. | Bảng phân công quầy |

## Chặng 2. Consumer: vị trí đọc và lỗi

| Tập | Chủ đề | Kiểu | Bối cảnh | Lên video | Thử thêm trong source | Hình ảnh |
| --- | --- | --- | --- | --- | --- | --- |
| 12 | Config Kafka nằm ở đâu? Giá trị nào thực sự được dùng? | Truy tìm | Phòng máy | Cùng một config đặt ở nhiều nơi; truy ra giá trị nào đang có hiệu lực và vì sao. | Script so config broker, topic và client giữa hai môi trường. | Bảng nguồn giá trị |
| 13 | Commit offset là lưu điều gì? | Quan sát | Đọc truyện | Commit như kẹp dấu trang: đọc 5 record, lưu dấu, khởi động lại và xem đọc tiếp từ đâu. | Tự lưu lùi hoặc nhảy qua một số record. | Dải record có dấu trang |
| 14 | enable.auto.commit thay đổi việc lưu offset thế nào? | Phá rồi xem | Gửi email | Tắt đột ngột khi đang gửi email, một lần bật và một lần tắt auto commit; đếm email thiếu và lặp. | Đổi chu kỳ auto commit; tắt auto offset store. | Hộp thư giả lập, bảng đếm |
| 15 | auto.offset.reset được dùng khi nào? | Dự đoán | Phòng chat | Người mới vào phòng thấy tin cũ hay chỉ tin mới? Thử earliest, latest và người đã từng vào. | Thử giá trị error; thử khi offset đã lưu không còn dữ liệu. | Khung chat của ba người |
| 16 | Rebalance diễn ra như thế nào? | So sánh | Quầy soát vé | Thêm rồi rút một nhân viên khi khách đang vào; đo khoảng ngừng của từng partition. | So range với cooperative-sticky; thử static membership. | Timeline phân công |
| 17 | max.poll.interval.ms: điều gì xảy ra khi xử lý quá lâu? | Phá rồi xem | Xử lý video | Một video nặng xử lý lâu hơn giới hạn; consumer bị loại, việc được giao cho máy khác. | Tạm dừng partition trong lúc xử lý; chia nhỏ công việc. | Timeline poll và xử lý |
| 18 | Consumer crash: đọc, xử lý và commit có những cửa sổ lỗi nào? | Phá rồi xem | In vé | Kill trước và sau lúc in, với hai thứ tự commit; đếm vé mất và vé in trùng. | Chạy nhiều lần với điểm kill ngẫu nhiên có seed, tổng hợp kết quả. | Vé in ra và ma trận lỗi |
| 19 | Consumer lag là gì? Khi nào nên tăng consumer? | Đo | Flash sale | Đơn đổ vào nhanh hơn tốc độ xử lý; xem lag tăng, thêm consumer rồi xem lag giảm. | Thêm consumer vượt số partition; làm chậm DB giả lập để thấy thêm consumer không giúp. | Biểu đồ lag theo thời gian |

## Chặng 3. Producer và lưu trữ

| Tập | Chủ đề | Kiểu | Bối cảnh | Lên video | Thử thêm trong source | Hình ảnh |
| --- | --- | --- | --- | --- | --- | --- |
| 20 | Producer retry và timeout: gửi không thành công được báo ra sao? | Phá rồi xem | Cảm biến nhà kính | Ngắt mạng khi cảm biến đang gửi; theo dõi record nào gửi lại được, record nào báo thất bại. | Đổi thời gian ngắt ngắn hoặc dài hơn timeout; làm đầy hàng đợi của producer. | Timeline gửi, thử lại, kết quả |
| 21 | linger.ms và batch.size: gom message rồi đo | Đo | Cảm biến nhà kính | Cùng lượng dữ liệu, đổi linger.ms rồi đo số request và độ trễ. | Ma trận nhỏ linger.ms × batch.size ở tải thấp và cao, chỉ ra giới hạn đang có tác dụng. | Hai biểu đồ request và độ trễ |
| 22 | compression.type: nén dữ liệu để đổi lấy điều gì? | Đo | Kho dữ liệu | Nén log JSON và ảnh JPEG; xem loại nào giảm đáng kể, loại nào gần như không. | So none, gzip, lz4, zstd về dung lượng và CPU; đổi kích thước batch. | Biểu đồ dung lượng |
| 23 | Segment và retention.ms: dữ liệu cũ bị dọn khi nào? | Quan sát | Camera an ninh | Ghi hình liên tục, theo dõi file segment được đóng, đánh dấu xóa rồi biến mất. | Đổi retention theo thời gian và dung lượng; đo độ trễ giữa hết hạn và xóa thật. | Danh sách file theo thời gian |
| 24 | Log compaction: khi nào Kafka chỉ giữ giá trị mới nhất của mỗi key? | So sánh | Giá cổ phiếu giả lập | Topic thường giữ mọi lần đổi giá; topic compact sau khi dọn còn giá mới của từng mã, trừ phần chưa dọn. | Gửi tombstone để xóa một mã; dựng lại bảng giá từ topic. | Hai bảng trước và sau khi dọn |

## Chặng 4. Cụm Kafka và độ bền

| Tập | Chủ đề | Kiểu | Bối cảnh | Lên video | Thử thêm trong source | Hình ảnh |
| --- | --- | --- | --- | --- | --- | --- |
| 25 | Từ một broker đến một cụm ba broker | Tự dựng | Bán vé concert | Dựng ba broker, tạo topic có ba bản sao và chỉ ra từng bản nằm ở đâu. | Thử replication factor lớn hơn số broker; xem controller nào đang hoạt động. | Bản đồ broker và bản sao |
| 26 | Leader, follower và ISR là gì? | Quan sát | Bán vé concert | Tạm dừng một follower, xem nó rời ISR rồi bắt kịp trở lại. | Tăng tải trong lúc follower dừng; so thời gian bắt kịp. | Bản đồ ISR đổi theo metadata |
| 27 | acks: producer đang chờ xác nhận của ai? | So sánh | Bán vé concert | Bán vé với acks 0, 1, all; so độ trễ và thời điểm báo “đã đặt”. | Tắt leader ngay sau xác nhận, thử tìm vé đã báo thành công nhưng mất; ghi rõ nếu không tái hiện được. | Ba làn gửi chạy song song |
| 28 | min.insync.replicas thay đổi điều kiện nhận ghi thế nào? | Dự đoán | Bán vé concert | Tắt dần từng broker; đoán lúc nào hệ thống ngừng nhận vé với min ISR 1 và 2. | Lập bảng acks × min ISR × số broker còn sống. | Bảng nhận hoặc từ chối |
| 29 | Một broker chết: dữ liệu và việc đọc/ghi ra sao? | Phá rồi xem | Bán vé concert | Tắt broker đang làm leader giữa lúc bán; đếm số giây gián đoạn và đối chiếu vé đã xác nhận. | Tắt controller; tắt broker thứ hai; bật lại và đo thời gian phục hồi. | Đồng hồ sự cố và biểu đồ vé |
| 30 | Producer idempotence giải quyết việc gửi lặp nào? | Phá rồi xem | Bán vé concert | Chặn phản hồi của broker để producer gửi lại; so số record khi tắt và bật idempotence. | Gọi gửi hai lần từ ứng dụng để thấy idempotence không chặn loại lặp này. | Hai topic đặt cạnh nhau |

## Chặng 5. Kết hợp hệ thống

| Tập | Chủ đề | Kiểu | Bối cảnh | Lên video | Thử thêm trong source | Hình ảnh |
| --- | --- | --- | --- | --- | --- | --- |
| 31 | Kafka + database: vì sao một yêu cầu có thể trừ tiền hai lần? | Phá rồi xem | Ví điện tử | Dùng POC hiện có: DB đã trừ tiền, consumer chết, đọc lại và trừ lần hai. | Đổi điểm kill; đảo thứ tự commit để thấy bỏ sót. | Số dư và sổ giao dịch |
| 32 | Chống trừ tiền lặp bằng khóa nghiệp vụ và DB transaction | Sửa lỗi | Ví điện tử | Dùng POC hiện có: chạy lại đúng lỗi cũ, lần hai bị bỏ qua nhờ khóa nghiệp vụ. | Gửi trùng ở offset mới, rollback, 8 yêu cầu đồng thời, cùng khóa nhưng khác số tiền. | Sổ giao dịch trước và sau khi sửa |
| 33 | Ghi database và phát event: có thể lệch nhau ở đâu? | Phá rồi xem | Đặt phòng khách sạn | Crash giữa lưu DB và gửi event: có phòng đã đặt nhưng không có email. Đảo thứ tự: có email nhưng không có phòng. | Chạy 100 lượt với lỗi ngẫu nhiên có seed, đếm từng kiểu lệch. | Bảng DB cạnh hộp thư |
| 34 | Kafka transaction bao trùm những thao tác nào? | So sánh | Đổi điểm thưởng | Đọc và ghi Kafka trong transaction rồi abort; so read_committed với read_uncommitted. | Thêm thao tác ghi DB để chỉ ra DB không rollback theo. | Hai góc nhìn của consumer |
| 35 | Transactional outbox: lưu nghiệp vụ và ý định phát event | Sửa lỗi | Đặt phòng khách sạn | Chạy lại lỗi tập 33 với bảng outbox: phòng và event cùng có hoặc cùng không. | Chạy lại 100 lượt lỗi của tập 33, so số ca lệch. | Hai bảng DB đổi cùng lúc |
| 36 | Outbox relay: khi phát thành công nhưng chưa đánh dấu đã gửi | Phá rồi xem | Đặt phòng khách sạn | Relay chết sau khi gửi; event gửi lại nhưng khách chỉ nhận một email. | Chạy hai relay cùng lúc; tắt chống lặp để thấy khác biệt. | Timeline outbox, topic, hộp thư |
| 37 | Đổi cấu trúc message mà không làm hỏng consumer cũ | Phá rồi xem | Hồ sơ khách hàng | Consumer cũ đọc record thêm trường, đổi kiểu, bỏ trường; ghi lần nào chạy và lần nào lỗi. | Thêm bước kiểm tra tương thích để chặn thay đổi hỏng trước khi gửi. | Ma trận phiên bản |
| 38 | Retry khi xử lý lỗi: thử lại ở đâu, bao nhiêu lần? | So sánh | Gửi tin nhắn SMS | Nhà mạng giả lập lỗi tạm thời: thử lại tại chỗ làm cả hàng chờ, retry topic cho tin khác đi tiếp nhưng có thể đổi thứ tự. | Thêm backoff và giới hạn số lần; tạo lỗi kéo dài. | Hai hàng chờ chạy song song |
| 39 | Dead-letter topic: tách record không thể xử lý | Phá rồi xem | Nhập hóa đơn | Một hóa đơn hỏng chặn cả hàng; chuyển nó sang dead-letter topic để phần còn lại chạy tiếp. | Phân loại lỗi tạm thời và lỗi dữ liệu; crash giữa ghi DLT và commit. | Băng chuyền và khay lỗi |
| 40 | Đưa dữ liệu trở lại luồng xử lý một cách có kiểm soát | Tự dựng | Nhập hóa đơn | Sửa nguyên nhân, xem trước danh sách, rồi phát lại đúng nhóm hóa đơn đã chọn mà không ghi trùng. | Giới hạn tốc độ, dừng giữa chừng, chạy tiếp; đối chiếu nhật ký. | Công cụ có bước xem trước |

## Chặng 6. Kiến trúc, vận hành và con người

| Tập | Chủ đề | Kiểu | Bối cảnh | Lên video | Thử thêm trong source | Hình ảnh |
| --- | --- | --- | --- | --- | --- | --- |
| 41 | Một hệ thống đơn hàng cần Kafka ở chỗ nào? | Ra quyết định | Cửa hàng online | Cùng yêu cầu, chạy bản gọi trực tiếp và bản dùng Kafka khi dịch vụ email chết; so được gì và mất gì. | Thêm phương án hàng đợi trong PostgreSQL; chấm theo cùng bộ yêu cầu. | Hai kiến trúc và bảng so sánh |
| 42 | Đo tải rồi chọn partition và số consumer | Đo | Flash sale | Đo tải, tính số partition và consumer, rồi chạy lại để kiểm tra phép tính. | Đổi phân bố key để một partition bị nóng; thử thời gian xử lý khác nhau. | Biểu đồ dự đoán và thực đo |
| 43 | Bảo mật cơ bản: ai được kết nối, ai được đọc và ghi? | Phá rồi xem | Bệnh viện giả lập | Ba client: hợp lệ, sai mật khẩu, không có quyền đọc; so ba kết quả. | Thu hồi quyền khi đang chạy; so gói tin trước và sau khi bật TLS trên máy local. | Cổng kiểm soát và log từ chối |
| 44 | Theo dõi hệ thống: metric nào dẫn đến hành động nào? | Truy tìm | Flash sale | Một sự cố giấu nguyên nhân; đi từ cảnh báo lag, qua metric liên quan, đến thao tác xử lý. | Ba sự cố khác nhau: consumer chậm, partition nóng, broker chết; người xem tự chẩn đoán. | Dashboard thật |
| 45 | Khi tự động hóa cần chuyển sang con người | Diễn tập | Ví điện tử | Cổng thanh toán giả lập timeout, chưa rõ đã trừ tiền chưa; hệ thống dừng tự thử lại và chuyển người đối soát. | Hai người cùng xử lý một ca; người không đủ quyền; kiểm tra nhật ký. | Màn hình duyệt ca |

## Lưu ý kỹ thuật theo tập

- **Tập 07:** Ghi rõ client, partitioner và số partition đang dùng.
- **Tập 08:** Không key không bảo đảm lần nào cũng sai thứ tự; ghi số lần chạy và tỷ lệ gặp.
- **Tập 13:** Phân biệt offset của record hiện tại với offset kế tiếp được lưu.
- **Tập 14:** Công bố cả chính sách auto offset store của SDK.
- **Tập 16:** Tập 11 xem kết quả phân công, tập này xem quá trình.
- **Tập 18:** Gọi tên at-most-once, at-least-once và nêu giới hạn của exactly-once.
- **Tập 21:** Đo bằng số liệu của client; ghi tải thực tế.
- **Tập 23:** Không coi retention là đồng hồ xóa chính xác; dùng segment trong giới hạn hợp lệ của version.
- **Tập 24:** Compaction chạy nền; phải chờ và ghi phần chưa được dọn. Liên hệ topic lưu offset.
- **Tập 25:** Giải thích replication factor và vai trò controller (KRaft).
- **Tập 27:** Giữ replication, min ISR và workload cố định.
- **Tập 29:** Ghi rõ acks, min ISR và timeout đang dùng.
- **Tập 30:** Đặt enable.idempotence tường minh; mặc định của Java và librdkafka khác nhau.
- **Tập 37:** Giới thiệu vai trò của schema và kiểm tra tương thích.
- **Tập 40:** Mỗi lần phát lại phải có nhật ký và giới hạn.
- **Tập 42:** Công bố máy chạy, workload và phân bố key; nhắc hệ quả đổi partition với key.
- **Tập 43:** Chỉ dùng bí mật thử nghiệm sinh tại máy, không đưa vào repo.
- **Tập 45:** Không gọi ngân hàng hay cổng thanh toán thật.

## Quy tắc chung

- Mỗi thí nghiệm chỉ đổi một biến; các biến còn lại được ghi rõ.
- Lỗi khó tái hiện thì chạy nhiều lần, công bố số lần chạy và số lần gặp. Không dựng kết quả giả.
- Mọi bối cảnh đều là dữ liệu giả lập, không dùng dữ liệu cá nhân thật.
- Mỗi POC có lệnh chạy, kết quả cần thấy và lệnh dọn.
