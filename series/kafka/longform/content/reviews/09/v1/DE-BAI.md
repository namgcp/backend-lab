# Đề bài — bài 09 "Gửi dữ liệu khi mạng lỗi: retry, timeout và xác nhận gửi"

Video tiếng Việt khoảng 13–15 phút, một người kể chuyện (giọng nam, trầm, gần gũi). Người nghe: lập trình viên từng gọi REST API, đã xem bài 01 tới 08. Người ta phải muốn nghe tiếp kể cả khi không nhìn hình.

Đề tài dễ thành danh sách timeout. Phải là một chuyện: chú Thịnh bấm đặt món, máy báo lỗi, chú bấm lại. Có hôm chú nhận một tô, có hôm hai tô, mà màn hình hai hôm giống nhau từng chữ. Bạn đi tìm xem khác nhau chỗ nào.

## Các bài trước đã kể gì (đọc `../../05/v3/FINAL.md`, `../../07/v2/FINAL.md`, đó là giọng văn chuẩn; và `../../08/` bản FINAL mới nhất)

- Bài 01–03: Kafka là bộ sổ chung; quyển; mỗi bếp một quyển; cùng key thì cùng quyển và giữ thứ tự.
- Bài 05: ứng dụng gửi xong là nói "đã nhận" liền, chú Thịnh dắt cả họ tới mà quán không có đơn. Đã sửa: **đợi Kafka trả lời rồi mới nói với khách**. Bài đó cũng đã kể đơn to quá thì kẹt ngay ở cửa ứng dụng, và cách hỏi cấu hình đang có hiệu lực.
- Bài 06–08: chỗ dải nằm; quán chọn thà dư; bếp chết giữa bưng và báo; cái kệ có ô theo mã đơn làm cho đơn tới tay hai lần mà khách vẫn một phần; lag.

KHÔNG kể lại "nói sớm quá thì sai" như phát hiện mới. Bài này bắt đầu từ chỗ quán **đã** đợi câu trả lời, và hỏi: nếu câu trả lời không bao giờ tới thì sao?

Các chữ chưa xuất hiện trong lời bài nào: **acks**, **timeout** theo nghĩa phía gửi. Chữ **idempotent** đã giải thích ở bài 08 (làm lần thứ hai mà kết quả vẫn như một lần), dùng lại được mà không giảng lại.

Nhân vật: chú Thịnh (khách), Khoa, anh Sơn, chị quản lý, sếp, và "bạn" là người viết phần mềm.

Câu treo cuối bài 08 (theo đề bài 08; đối chiếu lại với FINAL của bài 08 khi có): khách bấm đặt món, điện thoại xoay vòng vòng, mạng rớt. Đơn đó đã vào quyển chưa? Bấm lại sợ thành hai, không bấm sợ không có gì. Phải chạm vào ngay cảnh đầu, và trả lời thật trước giữa bài: **từ phía ứng dụng, có lúc không thể biết.**

**Lưu ý, theo bản nháp `../../08/v3/FINAL.md` lúc viết đề bài này:** người hỏi là **mẹ của cô bé đeo cặp**, đứng dưới hầm xe bệnh viện, sóng chập chờn, đặt tô hủ tiếu cho con; câu cuối là "rồi giờ chị có bấm không em?". Nếu bản đó giữ nguyên thì chị thay chú Thịnh ở mọi chỗ dưới đây (một tô, hai tô, ba tô của cô bé), và chú Thịnh lui về vai phụ hoặc bỏ. Sóng ở hầm xe là khúc **điện thoại tới ứng dụng**, thí nghiệm thì làm hỏng khúc **ứng dụng tới Kafka**. Phải nối cho thật: đường đi của đơn có hai khúc, khúc nào mất lời đáp thì người đợi cũng rơi vào đúng thế khó đó; mình dựng lại khúc sau vì khúc đó phần mềm của quán lo. Một hai câu là đủ, đừng để người nghe tưởng đã đo cái điện thoại của chị.

## Người nghe phải mang về được

1. Gọi `send` xong chưa có nghĩa là gì. Kết quả nằm ở chỗ khác, về sau: thành công hoặc lỗi.
2. Hết giờ nghĩa là "tôi không biết", không phải "đơn không vào". Đơn chưa hề tới và đơn tới rồi mất lời đáp cho cùng một câu lỗi.
3. Có hai kiểu làm lại. Phần mềm tự gửi lại thì Kafka nhận ra là đơn cũ. Khách bấm lại là một lần gửi mới, Kafka không nhận ra. Muốn nhận ra thì phải giữ nguyên mã đơn, và nơi nhận chịu nhớ mã.
4. "Thành công" chỉ đáng tin bằng thứ mình chịu đợi: `acks=0` thì không ai trả lời mà vẫn báo thành công. Đổi `acks` thành 1 thì mất luôn lớp chống trùng, không ai la.
5. Lời gọi `send` có thể đứng lại, và người phải đợi là người không đặt món.

Nếu phải bỏ bớt thì giữ 2, 3, 4. Đó là xương sống.

## Số liệu thật, chỉ được dùng đúng như sau

Hai mươi buổi, chạy trọn hai lượt. Ai được nhận, ai bị báo lỗi, quyển có đơn nào: giống nhau ở hai lượt. Số giây ghi lượt 1, trong ngoặc là lượt 2.

Cấu hình có hiệu lực, đọc từ log của chương trình đang chạy. **Mặc định, không ai ghi gì:** `acks=all` (log in là -1), `enable.idempotence=true`, `retries` 2.147.483.647, `delivery.timeout.ms` 2 phút, `request.timeout.ms` 30 giây, `linger.ms` 5, `max.block.ms` 60 giây, `buffer.memory` 32 MB. **Rút ngắn cho khỏi ngồi đợi:** ở các buổi ghi "hạn sáu giây" thì `delivery.timeout.ms` 6 giây, `request.timeout.ms` 2 giây.

Mạng hỏng do một chương trình Java đứng giữa ứng dụng và Kafka, biết gói nào là lời gửi đơn, gói nào là lời đáp. Ba kiểu: **đứt** (cắt hết, gọi lại không ai bắt máy), **câm** (đường dây còn đó mà nói gì cũng mất), **mất lời đáp** (đơn đi qua được, lời đáp bị chặn).

### Phần a: rớt ngắn, không ai phải làm gì (mặc định)

- Đứt 8 giây, mười sáu khách tới đều đều. Cả mười sáu được nhận, mỗi đơn đúng một dòng. Người bấm ngay lúc đứt nhìn vòng xoay 9,0 giây (8,8). Đây là phần "ngủ ngon", kể nhanh. Ở buổi này không có lượt **gửi lại** nào (retry bằng 0): mỗi đơn tới Kafka đúng một lần sau khi mạng về, và 11 trong 16 đơn bị giữ ngay trong lời gọi `send` nên chưa có giấy hẹn. Nói "tự nối lại rồi gửi đi", đừng nói "tự gửi lại".
- Chi tiết phụ: mạng về thì các đơn đang kẹt vào quyển **không theo thứ tự bấm**. Lượt 1, khách mười sáu bấm sau khách số bảy gần bảy giây mà nằm trước mười dòng; lượt 2 thì xáo kiểu khác, nên chỉ được nói "lộn thứ tự", không nói lộn ra sao. Mỗi khách một luồng riêng nên không ai hứa thứ tự; đừng nói Kafka làm lộn. Có thể bỏ.
- Rớt lâu, vẫn mặc định: **đúng 120 giây** (cả hai lượt) sau mới báo lỗi. Hai phút nhìn vòng xoay.

### Phần b: sốt ruột bấm ba lần (mặc định)

Đứt 8 giây, chú Thịnh bấm ở giây 0, giây 2,5, giây 5. Mạng về: cả ba lần đều được nhận, **ba dòng, ba tô**. Không có gì hỏng: chú nói ba lần thì quán nghe ba lần.

### Phần c: cùng một câu lỗi, hai sự thật (cao trào thứ nhất)

Hạn sáu giây. Chú Thịnh bấm, sáu giây sau máy báo lỗi, mạng về, chú bấm lại.

| | Hôm thứ nhất: dây đứt | Hôm thứ hai: mất lời đáp |
| --- | --- | --- |
| Đơn tới Kafka | chưa lần nào | tới 9 lần trong sáu giây |
| Khách thấy sau 6,0 giây | lỗi | lỗi |
| Quyển lúc đó | **trống** | **đã có đơn** |
| Sau khi bấm lại | 1 dòng, 1 tô | **2 dòng, 2 tô** |

- **Câu lỗi hai hôm giống nhau từng chữ** (chỉ khác tên quyển): `Expiring 1 record(s) … The request has not been sent, or no server response has been received yet.` Dịch: đơn chưa gửi đi, **hoặc** gửi rồi mà chưa nghe trả lời. Chính câu lỗi thú nhận là nó không biết. Đây là câu nên đọc chậm.
- Hôm thứ hai Kafka ghi đơn sau chừng mười mili giây. Sáu giây còn lại là ứng dụng đợi một câu trả lời đã nói rồi mà rớt dọc đường.
- Màn hình của quán hồi đó ghi "lỗi, mời đặt lại". Lời mời đó tạo ra tô thứ hai.
- Tới chín lần mà quyển chỉ có một dòng của lần bấm đó. Để dành câu hỏi "sao không thành chín dòng?" cho phần d.

### Phần d: ai chống trùng cho mình (cao trào thứ hai)

Tám khách, mỗi người bấm một lần, chỉ mất đúng một lời đáp, của đơn thứ năm. Mọi hạn giờ để mặc định.

| Buổi | Khách được báo | Trong quyển |
| --- | --- | --- |
| Mặc định | 8 đã nhận | 8 dòng |
| Chỉ ghi thêm `acks: 1` | 8 đã nhận | **9 dòng, đơn 5 hai lần** |
| `acks` vẫn all, tắt idempotence | 8 đã nhận | 9 dòng, đơn 5 hai lần |

- Ở cả ba buổi, phần mềm gửi lại đơn 5 một lần, sau chừng một phần mười giây. Khách không thấy gì. Không ai bấm hai lần.
- Mặc định: mỗi lần gửi có số thứ tự, Kafka thấy số cũ thì không ghi nữa mà trả lời "đã ghi rồi". Trong nghề là idempotent producer. (Cơ chế là kiến thức tài liệu; phần đo được là gói tới hai lần, quyển một dòng.)
- Buổi thứ hai: không ai đụng tới chống trùng. Chỉ đổi `acks`, và client **tự tắt** nó. Lời báo duy nhất là một dòng mức INFO: `Idempotence will be disabled because acks is set to 1, not set to 'all'.` Hỏi cấu hình đang chạy thì thấy `enable.idempotence=false`. Rất khớp với bài học bài 05.
- Nặng nhất: `acks: 1`, mất mọi lời đáp, hạn sáu giây. Chú Thịnh bấm **một** lần, máy báo **lỗi**, trong quyển có **chín dòng** (cả hai lượt đều chín). Cùng sự cố đó với mặc định: một dòng.
- Đừng kết luận `acks=1` ghi kém bền hơn: có một broker, bài này không đo được. Bài 14 nói.

### Phần e: khách bấm lại thì ai nhận ra (trả lời trọn câu treo)

Chạy lại hôm thứ hai của phần c và phần b, lần này mã đơn sinh ra **một lần** lúc khách mở giỏ hàng, bấm mấy lần vẫn mã đó. Bếp có cái kệ đánh số của bài 08.

| | Mỗi lần bấm một mã mới | Bấm lại giữ nguyên mã |
| --- | --- | --- |
| Tới rồi, mất lời đáp, bấm lại | 2 dòng, **2 tô** | 2 dòng, **1 tô** |
| Bấm ba lần lúc mạng đứt | 3 dòng, **3 tô** | 3 dòng, **1 tô** |

- Quyển vẫn có hai, ba dòng. Kafka không gộp: với nó mỗi lời gọi `send` là một đơn mới, dù chữ bên trong y hệt. Người gộp là kệ của bếp.
- Câu trả lời cho chú Thịnh: chú cứ bấm lại, miễn là ứng dụng nhớ đó vẫn là đơn cũ.
- Màn hình nên nói thật: "quán chưa chắc đã nhận được, chú bấm lại không sao". Đây là lời khuyên thiết kế, chưa thử với người thật.

### Phần f: thành công mà không có gì (ngắn, sắc)

Mười hai khách, mạng câm gần ba giây ở giữa.

- `acks: 0`: cả mười hai được báo đã nhận trong chừng một phần trăm giây. Trong quyển có **sáu**. Sáu khách kia mất đơn, không một lỗi nào được báo về, vì ứng dụng dặn "khỏi trả lời". Kết quả "thành công" đó ghi số dòng là -1, tức chính nó cũng không biết đơn nằm ở đâu.
- Mặc định, cùng sự cố: mười hai đơn đủ mười hai, đúng thứ tự, người đợi lâu nhất 2,9 giây (2,9).
- Nối bài 05: quán đã sửa thành đợi trả lời rồi mới nói. Nhưng nếu đã dặn Kafka khỏi trả lời, thì đợi cái gì?

### Phần g: lời gọi `send` đứng lại, người không đặt món phải đợi (bất ngờ lớn nhất, cao trào thứ ba)

Ai cũng nói `send` là gọi xong về liền. Trang web thật, bốn luồng (mặc định tối đa hai trăm, rút lại cho bốn khách là đầy). Trang đã viết đúng bài: trả kết quả về sau, không bắt luồng đứng đợi.

| Buổi | Đơn hàng | Khách chỉ xem thực đơn |
| --- | --- | --- |
| Đang chạy ngon, đứt 15 giây | một đơn trước, bốn đơn sau; cả năm được nhận khi mạng về | đợi **13,2 giây (13,0)** |
| Cũng vậy, cho `send` đứng tối đa 1 giây | đơn đầu được nhận khi mạng về, bốn đơn sau bị báo lỗi sau 1,0 giây | đợi 0,5 giây (0,5) |
| Vừa mở ứng dụng, chưa gặp Kafka lần nào | bốn đơn đợi đủ **60,0 giây** rồi lỗi | đợi **58,1 giây (58,2)** |

- Lúc mạng tốt, khách xem thực đơn có liền (dưới một phần mười giây).
- Đơn **đầu tiên** sau khi đứt mạng thì `send` trả về trong vài mili giây. Các đơn sau bị giữ **ngay trong lời gọi**, có đơn 13,7 giây (13,5). Bốn luồng bị giữ thì không còn ai đưa thực đơn.
- Vì sao: mất hết đường tới Kafka, client bản này bỏ những gì đã biết về các quyển rồi hỏi đường lại từ đầu (mặc định `metadata.recovery.strategy=rebootstrap`). Chưa biết quyển nằm đâu thì `send` đợi, lâu nhất là `max.block.ms`, mặc định 60 giây. Đã kiểm bằng cách đổi đúng một dòng đó thành `none`: không lời gọi nào bị giữ vì chuyện này nữa. Trong lời chỉ cần nói "nó quên mất đường, phải hỏi lại, mà chưa hỏi được thì đứng".
- **Hạn sáu giây mà có người đợi hơn mười giây:** đứt 10,5 giây, khách tới mỗi giây. Khách thứ tư bấm ngay lúc đứt, bị báo lỗi sau 6,0 giây. Khách thứ năm tới sau một giây, đợi **10,4 giây (10,5)** rồi được nhận. Đồng hồ sáu giây chỉ chạy sau khi `send` trả về; đoạn đứng trong lời gọi là một đồng hồ khác. Kể hoặc bỏ tùy nhịp.
- Hai kiểu lỗi khác nhau ở chỗ quan trọng nhất. Lỗi **ném ngay tại lời gọi** (đã thử ba kiểu: chưa biết đường tới quyển, bộ đệm đầy, đơn quá to): đơn của **lần gọi đó** chưa rời ứng dụng, quyển không có ở mọi buổi, bấm lại được. Nhưng nếu trước đó đã có một lần hết giờ thì cả đơn vẫn là "chưa biết". Lỗi **về sau** vì hết giờ: không biết. Ứng dụng chỉ bắt một kiểu thì sót kiểu kia; đây là suy từ chỗ lỗi xuất hiện, chưa viết riêng ứng dụng bắt thiếu.
- Bộ đệm đầy (phụ, có thể bỏ): bộ đệm rút còn 64 KB, đơn nặng 10 KB. Bốn đơn đầu trôi, đơn thứ năm và thứ sáu đứng 3,0 giây rồi ném lỗi.
- Buổi đổi `none` lòi ra một chuyện lạ (phụ, chỉ để viết đúng): các đơn kẹt đi chung một chuyến, hạn tính từ đơn đầu của chuyến, nên khách thứ mười vừa bấm đã bị báo lỗi gần như tức thì. Đây không phải mặc định; khuyên bỏ khỏi lời.

## Ai làm việc gì (viết cho đúng)

- **Thư viện Kafka trong ứng dụng (client):** tự nối lại, tự gửi lại, đếm hạn giờ, đánh số để chống trùng, giữ lời gọi khi chưa biết đường. Dòng log ghi lại: `Got error produce response … retrying`, do luồng gửi của client in ra.
- **Kafka (broker):** ghi, thấy số cũ thì không ghi lại, trả lời. Nó không biết lời đáp của mình có tới nơi hay không.
- **Spring (KafkaTemplate):** trả về một kết quả sẽ có sau; lỗi có liền thì nó ném ngay tại chỗ gọi.
- **Ứng dụng của bạn:** quyết định nói gì với khách, sinh mã đơn lúc nào, có gọi `send` lần nữa không.
- **Bếp:** nhận ra mã đơn đã làm rồi.

## Giới hạn phải tôn trọng

- Không nói "send thành công là đã lưu". Nói được: ở buổi `acks=all`, một broker, đơn nào được báo thành công cũng có trong quyển.
- Một broker, một bản sao. Không giải thích `acks=all` là đợi những ai, không nói về bản sao, `min.insync.replicas` (bài 14), broker chết (bài 15). Được nói một câu: khi có nhiều máy, chữ "đã nhận" còn phải bàn thêm.
- Chưa thử khúc **từ điện thoại tới ứng dụng**. Mạng rớt trong thí nghiệm là khúc ứng dụng tới Kafka. Mất lời đáp ở khúc kia cũng để lại cùng câu hỏi, nhưng đó là suy luận; nếu nói thì nói là suy ra.
- Các sự cố được đặt đúng chỗ, không phải tình cờ. Không nói mất lời đáp hay gặp cỡ nào.
- Không khuyên con số. Một giây cho `max.block.ms`, sáu giây cho hạn gửi là số thử. Cái giá của một giây: bốn đơn bị từ chối trong khi đợi thêm thì vào được.
- Không nói `acks=0` hay `acks=1` là sai. Nói mất gì khi chọn nó.
- Chuyện `send` đứng lại gắn với client 4.4.0, cấu hình mặc định, và lúc **mọi** đường tới Kafka đều mất. Có nhiều broker mà còn một đường thì chưa thử.
- Kệ của bếp ở bài này nằm trong bộ nhớ và bếp không chết. Khóa nghiệp vụ, transaction database là bài 16. Ghi database rồi phát event là bài 17, outbox bài 19. Đừng nhắc tên.
- Không nói "exactly once", "không bao giờ mất".
- Batch, linger, nén, thông lượng để dành bài 10. Đừng giải thích linger.
- Quán thu nhỏ, máy đang bận. Nói "chừng mười ba giây", "gần một phút"; không đọc số lẻ.

## Yêu cầu lời

- Viết như đang kể cho một đồng nghiệp nghe ở quán cà phê. Câu ngắn dài xen kẽ. Đọc thành tiếng phải trôi.
- Có mạch: một chuyện khiến người nghe khó chịu hoặc tò mò, thử cách hiển nhiên, vấp, hiểu ra. Mỗi cảnh trả lời một câu hỏi và mở ra câu hỏi kế.
- Nhân vật xuyên suốt: chú Thịnh, người luôn hỏi "vô sổ thật chưa con?". Bài này bạn phải học cách trả lời "con chưa biết" cho đàng hoàng. Người chịu hậu quả: chú Thịnh (hai tô, ba tô), sáu khách của `acks: 0`, và người khách chỉ muốn xem thực đơn. Có thể cho người khách đó là chị Hạnh.
- Gợi ý mạch:
  1. Vòng xoay. Chú Thịnh chìa điện thoại hỏi. Quán đã biết đợi Kafka trả lời, mà câu trả lời không tới.
  2. Gọi `send` rồi thì đang có cái gì trong tay? Như tờ giấy hẹn, chưa phải món. Rớt tám giây: chờ, rồi đâu vào đó.
  3. Rớt lâu: hai phút mới chịu báo lỗi. Rút còn sáu giây cho khách đỡ chờ.
  4. Báo lỗi, chú bấm lại, một tô. Bạn yên tâm: báo lỗi thì bấm lại.
  5. Hôm sau, y hệt màn hình đó, chú bấm lại. Hai tô.
  6. Đặt hai câu lỗi cạnh nhau. Giống từng chữ. Lần theo đơn: hôm sau nó tới gần như ngay lúc bấm, lời đáp rớt dọc đường.
  7. Hết giờ là "không biết". Không có cách nào đứng ở phía ứng dụng mà phân biệt được chỉ bằng câu lỗi đó.
  8. Khoan, phần mềm gửi tới chín lần mà sao chỉ một dòng? Số thứ tự.
  9. Sếp nghe nói `acks: 1` nhanh hơn, bảo ghi vô một dòng. Khách bấm một lần, máy báo lỗi, chín dòng. Ai tắt? Không ai cả, và một dòng nhắc nhỏ xíu.
  10. Nhanh hơn nữa: `acks: 0`. Mười hai dấu xanh, sáu đơn.
  11. Trả về mặc định. Còn chú Thịnh bấm lại thì sao, số thứ tự có cứu không? Không, đó là lời nói mới.
  12. Mã đơn sinh một lần ở giỏ hàng, cái kệ của Khoa. Hai dòng, một tô. Trả lời chú Thịnh.
  13. Tưởng xong. Mạng đứt mười lăm giây, chị Hạnh chỉ mở thực đơn ra coi mà cũng xoay vòng vòng. Chị có đặt gì đâu.
  14. `send` đứng lại. Vì sao. Ai bị giữ. Cho nó đứng một giây thôi, và cái giá.
  15. Hai loại lỗi: chưa rời tay, và không biết. Màn hình mới nói thật với khách.
  16. Quán vắng. Móc sang bài 10.
- Ba bản, ba góc mở khác nhau:
  - **A · Con chưa biết.** Mở bằng chú Thịnh chìa cái điện thoại đang xoay, hỏi "vô sổ chưa con?", và bạn nhận ra mình không trả lời được.
  - **B · Hai cái màn hình giống hệt.** Mở bằng hai tấm ảnh chụp màn hình của hai hôm, cùng một câu lỗi; một hôm một tô, một hôm hai tô. Rồi đi tìm chỗ khác nhau như phá án.
  - **C · Người không đặt món.** Mở bằng chị Hạnh chỉ xem thực đơn mà đợi mười mấy giây, trong khi đơn đang kẹt là của người khác. Lần ngược về mạng rớt và vòng xoay của chú Thịnh. Câu treo của bài 08 vẫn phải được chạm tới trong hai cảnh đầu.
- Ai đặt món gì là phần truyện. Số đơn, số giây là phần chạy thật, phải nói là quán thu nhỏ. Chuyện sếp đòi `acks: 1` là truyện; kết quả là thật. Không nói `acks: 1` nhanh hơn bao nhiêu, chưa đo.
- Tên cấu hình rất khó nghe. Cả bài không quá ba tên tiếng Anh: **acks** (bắt buộc), **delivery timeout**, và một trong hai **max block** hoặc **idempotence**. Mỗi cái giải thích một lần khi vừa cần. `send` được đọc là "send" hoặc "lệnh gửi", giữ một cách suốt bài. Đừng đọc chữ CompletableFuture; gọi là "tờ giấy hẹn" hoặc một tên riêng, giữ suốt bài.
- Câu lỗi tiếng Anh: đọc bản dịch, trên hình hiện vài chữ gốc.
- Phân biệt cho tai: "gửi lại" là phần mềm, "bấm lại" là khách. Không dùng lẫn.
- Không đọc bảng. Con số đáng nhớ: hai phút; hai tô; chín lần một dòng; bấm một lần chín dòng; mười hai dấu xanh sáu đơn; mười ba giây để xem thực đơn.
- Không nhắc source, repo, lab, README, "video này", "cảnh sau", "như trên hình". Tối đa một câu gần cuối nói có thể tự chạy lại, hướng dẫn ở phần mô tả.
- Rào đón tối đa ba câu cả bài.
- Tránh giọng văn máy: "không chỉ… mà còn", "hãy cùng khám phá", "chìa khóa", dấu gạch ngang nối ý, liệt kê ba thứ cho đủ bộ, câu chốt sáo, câu hỏi tu từ dồn dập.
- Viết số bằng chữ trong lời đọc. Tránh chữ gần âm đứng gần nhau ("đơn" và "đợi", "đáp" và "đắp", "sổ" và "số"), "từ không" (viết "từ số không"), số đứng sát chữ "một", câu cụt ba bốn chữ.
- Tổng 3.000–3.300 từ (đếm theo dấu cách). 15–16 cảnh.

## Câu cuối, mở sang bài 10 (đo rồi chỉnh producer)

Lúc mạng về, các đơn đang kẹt không đi từng cái: ở buổi đứt tám giây, mười hai đơn lên chung một chuyến (cả hai lượt). Khoa hoặc sếp thấy vậy hỏi: ủa, gom chung một chuyến được thì sao bình thường mình chạy mỗi đơn một chuyến? Gom lại chắc đỡ hơn, mà bắt khách đợi cho đủ chuyến thì đợi bao lâu là vừa? Bạn định đáp đại một con số, rồi thôi: cái này phải đo. Chỉ đặt câu hỏi, không đoán gom thì nhanh hay chậm hơn.

## Hình (ghi một dòng mỗi cảnh)

Ít chữ, tối đa 18 từ một khung, không code, không chụp tệp cấu hình. Có sẵn: điện thoại, quyển có số dòng, thẻ đơn, bếp, kệ đánh số, đồng hồ, người. Gợi ý:

- Sợi dây nối điện thoại quán với Kafka, hai làn: làn đi và làn về. Hôm thứ nhất cả hai làn đứt. Hôm thứ hai chỉ làn về bị cắt, thẻ đơn vẫn chạy qua.
- Hai điện thoại cạnh nhau, cùng một câu lỗi; phía sau tấm vách, một quyển trống, một quyển có đơn.
- Thẻ đơn chạy qua chín lần, mỗi lần đóng cùng một con số; quyển chỉ sáng một dòng. Rồi con số biến mất, quyển dài ra chín dòng.
- Mười hai điện thoại xanh, quyển sáu dòng.
- Bốn người phục vụ đứng chôn chân ở quầy, tay cầm tờ đơn; chị Hạnh giơ tay xin thực đơn, không ai rảnh.
- Hai dòng cùng mã đi tới kệ, tô thứ hai chạm ô đã đầy.

Dữ liệu để phát lại: `videos/09-did-it-arrive/send.json`. Sự kiện: `PRESSED`, `SEND_CALLED`, `SEND_RETURNED`, `SEND_THREW`, `FUTURE_OK`, `FUTURE_FAILED`, `TOLD`, `NET`, `REQUEST_PASSED`, `REQUEST_LOST`, `REPLY_CUT`, `REPLY_PASSED`, `SERVED`, `SKIP`, `MENU_ASKED`, `MENU_GOT`, `BOOK` (có `written_at`), `BOOK_COUNT`, `CONFIG`, `LOG`, `METRICS`. Tên buổi ở README của lab. Mọi mốc `ms` chung một đồng hồ; phải trừ mốc đầu buổi. Đếm lại bằng `numbers.py`.

## Cách ghi

Markdown: dòng đầu `# Tiêu đề video`, rồi `Góc mở: …`. Mỗi cảnh `## N · id-ngan · nhãn ngắn trên hình (tối đa 5 từ) · ten_canh_tieng_anh`, một dòng `Hình: …`, sau đó mỗi nhóm câu đọc là một đoạn riêng.
