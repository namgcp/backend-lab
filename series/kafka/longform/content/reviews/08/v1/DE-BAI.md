# Đề bài — bài 08 "Consumer crash và backlog: chỗ nào mất, chỗ nào lặp?"

Video tiếng Việt khoảng 13–15 phút, một người kể chuyện (giọng nam, trầm, gần gũi). Người nghe: lập trình viên từng gọi REST API, đã xem bài 01 tới 07. Người ta phải muốn nghe tiếp kể cả khi không nhìn hình.

Đề tài dễ vỡ làm hai bài: nửa đầu crash, nửa sau lag. Phải là một chuyện: một lần cúp điện để lại hai món nợ. Món đầu là những phần ăn bưng dư hoặc quên bưng. Món sau là đống đơn dồn lại. Khoa đi trả từng món, và lần nào cách sửa đầu tiên nghe cũng hợp lý mà trật.

## Các bài trước đã kể gì (đọc `../../06/v3/FINAL.md` và `../../07/v2/FINAL.md`, đó là giọng văn chuẩn)

- Bài 01–03: Kafka là bộ sổ chung; mỗi tên nhóm có dải đánh dấu; ba quyển, mỗi quyển một bếp trong nhóm; cùng key thì vào cùng quyển và giữ thứ tự.
- Bài 04: trùng tên nhóm thì bị chia đơn. Bài 05: cấu hình có hiệu lực, mẻ mười đơn.
- Bài 06: đang đọc và đã lưu là hai vị trí. Báo sau mỗi mẻ thì nấu lại từ đầu mẻ; báo trước khi nấu thì mất đơn của bác xe ôm; báo từng đơn thì dư ít hơn; giao luồng khác; tự lưu; mất dải. Quán chọn **thà dư**, và đang để kiểu xong mẻ mới báo. Bài đó đã nói: chết giữa bưng và báo thì vẫn nấu lại, "kẽ hở đó hẹp, nhưng có thật. Buổi này điện không tắt trúng vào đó". **Bài 08 cho điện tắt trúng vào đó.**
- Bài 07: Kafka chỉ nghe tiếng báo; bếp cúp điện thì hạn chờ mặc định bốn mươi lăm giây; nấu quá lâu thì bị rút tên; người dư so với số quyển thì đứng không (chỉ nói thoáng). Chị Hạnh nhận hai tô vì máy Khoa đứng hình.

KHÔNG kể lại những điều trên như điều mới. Nhắc một câu rồi đi tiếp. Đặc biệt, "báo trước thì mất" đã biết; cái mới là khoảng nguy hiểm rộng hay hẹp.

Chữ **lag** chưa xuất hiện trong lời của bài nào. Bài này giải thích lần đầu.

Nhân vật: anh Sơn, Khoa (bếp), chị quản lý, sếp, chú Thịnh (khách), và "bạn" là người viết phần mềm.

Câu treo cuối bài 07, của Khoa: em nấu xong, bưng ra tới bàn, khách cầm đũa rồi, chưa kịp báo thì cúp điện. Anh Sơn nói: thì anh nấu nữa chứ sao, quán mình chọn thà dư mà. Khoa hỏi: có cách nào để đơn tới tay mình hai lần, mà khách vẫn chỉ nhận một phần thôi không anh? Phải bắt đầu trả lời trong hai cảnh đầu, và trả lời xong trước giữa bài.

## Người nghe phải mang về được

1. Bưng rồi mới báo: chỉ lặp khi chết đúng giữa bưng và báo. Báo rồi mới nấu: mất nếu chết ở bất cứ lúc nào từ khi báo tới khi bưng, gồm cả lúc nấu.
2. Kafka giao lại đơn là đúng việc của nó. Đừng bưng lần hai là việc của ứng dụng: nhớ theo mã đơn, ở nơi còn sống sau khi bếp chết.
3. Bưng và ghi "đã bưng" mà là hai việc thì vẫn còn kẽ. Đảo thứ tự không bịt kẽ, chỉ đổi dư thành thiếu. Muốn hết kẽ thì bưng và ghi phải là cùng một việc.
4. Lag đếm đơn chưa báo xong. Nó không nói khách đợi bao lâu.
5. Trước khi gọi thêm người, hỏi: việc đang kẹt ở tay người, ở một quyển, hay ở cái lò chung?

Nếu phải bỏ bớt thì giữ 2, 3, 4. Đó là xương sống.

## Số liệu thật, chỉ được dùng đúng như sau

Hai mươi sáu buổi, chạy trọn hai lượt. Mọi kết quả đếm đơn (ai hai phần, ai không có gì) giống nhau ở hai lượt. Số giây ghi lượt 1, trong ngoặc là lượt 2.

Cấu hình chung, trừ khi nói khác: group protocol `classic`; assignor mặc định, Kafka báo là `range`; AckMode BATCH; `enable.auto.commit=false`; `syncCommits=true`; `max.poll.records=10`; `session.timeout.ms` 45 giây; `max.poll.interval.ms` 5 phút; mỗi bếp một luồng. Nấu là cho luồng ngủ đúng chừng đó, tức giả lập.

"Cúp điện" là giết tiến trình ngay (SIGKILL). Số phần ăn đếm từ **mặt bàn**, một tệp nằm ngoài bếp và ngoài Kafka, không theo lời của bếp.

### Phần a: bốn chỗ để chết

Mười sáu đơn chờ sẵn. Cho bếp chết ở đúng một điểm của đơn 16, mở lại, đếm bàn. Để chỉ nhìn một đơn, phần này báo từng đơn; hạn chờ rút còn sáu giây.

| Chết lúc | Bưng rồi mới báo (RECORD) | Báo rồi mới nấu (MANUAL_IMMEDIATE) |
| --- | --- | --- |
| vừa cầm đơn | sạch | sạch |
| báo rồi, chưa bắc chảo | không có điểm này | **mất đơn 16** |
| đang nấu dở | sạch, nấu lại từ đầu | **mất đơn 16** |
| bưng ra rồi (cách kia thì chưa báo) | **hai phần** | sạch |
| bưng và báo xong | sạch | trùng dòng trên |

- "Sạch" là đủ một phần, không dư không thiếu. Chết giữa lúc nấu mà bưng sau báo sau thì tốn một nồi dở, khách không biết gì.
- **Ý mới so với bài 06:** hai cách đều có khoảng nguy hiểm, nhưng không rộng bằng nhau. Báo từng đơn thì chỉ hở giữa đặt tô xuống và báo xong. **Quán báo cả mẻ thì hở từ lúc tô đầu mẻ chạm bàn tới lúc báo xong cả mẻ** (chết lúc đang nấu đơn 16, đơn 11 tới 15 vẫn bị dư). Cách kia hở từ lúc báo cho tới lúc bưng, trọn thời gian nấu. Đây là suy từ bốn điểm và thứ tự công việc; chưa đo xác suất, chưa đo khoảng hở mấy mili giây.

### Phần b: cuốn sổ "đã bưng" (trả lời câu treo, cao trào thứ nhất)

Trả về kiểu của quán: xong mẻ mới báo. Mười sáu đơn, bếp chết ở đơn 16, dải còn nằm sau đơn 10. Ở mọi buổi dưới đây, Kafka đều giao lại sáu đơn, 11 tới 16.

| Buổi | Chết lúc | Khách nhận |
| --- | --- | --- |
| Không có sổ | bưng 16 xong | sáu khách, mỗi khách hai phần |
| Có sổ: bưng, rồi ghi mã đơn | ghi xong | ai cũng một phần. Bếp mới mở lại nhận sáu đơn, tra sổ, bỏ qua cả sáu |
| Có sổ: bưng, rồi ghi | giữa bưng và ghi | 11–15 một phần, **16 hai phần** |
| Có sổ: ghi, rồi bưng | giữa ghi và bưng | 11–15 một phần, **16 không có gì** |
| Kệ có ô đánh số đơn | nấu xong, chưa đặt | ai cũng một phần (16 nấu hai lần, bưng một lần) |
| Kệ có ô đánh số đơn | đặt rồi, chưa báo | ai cũng một phần, bỏ qua cả sáu |

- Câu trả lời thật cho Khoa: có. Đơn tới tay hai lần, khách vẫn một phần. Người làm chuyện đó là **ứng dụng của bạn**, không phải Kafka. Kafka vẫn giao lại đủ sáu đơn ở mọi buổi.
- **Bất ngờ lớn nhất, nên là cao trào:** ghi trước rồi mới bưng. Lần này Kafka làm đúng việc của nó, nó giao lại đơn 16. Chính cuốn sổ của mình chặn lại: "đơn này bưng rồi". Dải bước qua, bốn đơn đứng sau vẫn chạy êm, không một dòng cảnh báo nào trong log. Cuốn sổ sinh ra để chống dư lại làm khách nhịn đói. Quán đã chọn thà dư, mà đi vòng một hồi lại về chỗ thiếu.
- Kệ: đặt tô vào ô số mười sáu. Tô nằm trong ô cũng chính là dấu "đã bưng"; ô có tô rồi thì không đặt được nữa. Hai việc thành một việc, không còn chỗ ở giữa để chết. Trong nghề gọi việc làm hai lần mà kết quả như một lần là idempotent (có thể nhắc đúng một lần, hoặc bỏ).
- Kệ giúp được vì nơi nhận chịu nhớ mã đơn. Nếu đầu ra là thứ không nhớ gì (đưa thẳng tô vào tay khách, gửi một tin nhắn) thì không có ô nào để đặt. Đây là lý lẽ, không phải thí nghiệm.
- Sổ, kệ trong buổi thử là tệp. Tệp còn đó khi bếp chết. Để trong bộ nhớ của bếp thì chết theo bếp (suy ra, chưa chạy).

### Phần c: món nợ thứ hai, đống đơn

Một quyển. Mỗi giây bốn khách, mỗi đơn 0,15 giây, vậy bình thường bếp theo kịp. Cúp điện, Khoa mở lại liền. Cấu hình mặc định, hạn chờ đủ bốn mươi lăm giây.

- Hơn bốn mươi lăm giây (45,2; 45,2) không ai cầm sổ. Kafka vẫn nhận đơn đều. Lúc có sổ lại, tồn **181 đơn** (cả hai lượt).
- Có sổ rồi, bếp nấu liên tục, thêm **86,7 giây (70,9)** nữa mới hết dồn. Nói: "nghỉ bốn mươi lăm giây, dọn hơn một phút mới xong". Lý do: bếp không chỉ dọn đơn cũ, khách mới vẫn tới; mỗi giây chỉ gỡ được phần dư sức.
- **Khách đầu tiên tới sau khi bếp có sổ** vẫn đợi **30,5 giây (28,2)**. Đèn sáng, bếp đỏ lửa, mà khách mới vẫn đợi, vì đứng sau một trăm tám mươi đơn. Người đợi lâu nhất: 45,2 (45,2) giây.
- Đường lag để vẽ, mỗi 10 giây từ lúc cúp điện, lượt 1: 1, 39, 80, 120, 160, 180, 160, 140, 118, 98, 78, 55, 33, 9, 0.

Lag: cuối quyển trừ vị trí nhóm đã báo. Dòng cuối của sổ và chỗ dải nằm, cách nhau mấy dòng thì lag bấy nhiêu.

### Phần d: con số lag nói dối? (cao trào thứ hai)

Hai quyển, mỗi quyển một bếp.

| Buổi | Quyển này | Quyển kia |
| --- | --- | --- |
| Cùng tồn 20 đơn | mỗi đơn 0,1 giây: khách cuối đợi 2,1 (2,1) | mỗi đơn 1 giây: khách cuối đợi 20,1 (20,1) |
| Trăm đơn với ba đơn | 100 đơn nhanh, 0,08 giây: khách cuối đợi 9,7 (8,3) | 3 đơn, đơn đầu 20 giây: khách cuối đợi **20,7 (20,2)** |

- **Bất ngờ:** nhìn bảng lag thì ai cũng chạy qua phụ bên trăm đơn. Người đợi lâu gấp đôi lại ở bên ba đơn. Bên trăm đơn về số không rồi mà bên kia vẫn đứng ở số ba, thêm hơn mười giây.
- Lag không nói dối, nó chỉ trả lời câu khác: còn mấy đơn chưa báo xong. Muốn biết khách đợi bao lâu thì đo từ lúc đơn vào sổ tới lúc món ra bàn.
- Lag tụt từng nấc mười vì xong mẻ mới báo: có lúc lag ở lượt 1 còn 99 mà khách thật sự đang đợi chỉ 88. Chi tiết phụ, có thể bỏ.

### Phần e: gọi thêm người

Ba quyển, 150 đơn tới một lượt, mỗi đơn 0,2 giây. Người đã đứng sẵn đủ trước khi đơn tới.

| | 1 người | 2 người | 3 người | 4 người |
| --- | --- | --- | --- | --- |
| Đơn chia đều ba quyển | 32,2 (30,5) | 21,6 (20,3) | 10,6 (10,1) | 11,2 (10,2) |
| Mọi đơn cùng một key | 32,1 (30,4) | | 31,2 (30,4) | |
| Mọi bếp chung một cái lò | 31,0 (30,3) | | 30,2 (30,2) | |

- Hai người không nhanh gấp đôi: ba quyển chia cho hai, một người ôm hai quyển (100 đơn), người kia một quyển (50 đơn), xong lúc 11,3 giây (10,2) rồi đứng không tới hết buổi.
- Bốn người: người thứ tư không có quyển nào. Bưng được số không phần.
- Cùng một key (tiệc của chú Thịnh, một trăm năm mươi phần, đều đứng tên chú): cả đống vào một quyển. Kafka vẫn chia đủ, **ai cũng cầm một quyển**, nhưng hai quyển kia trống trơn. Một người nấu 150, hai người nấu số không.
- Chung một lò: ba người, mỗi người 50 đơn, ai cũng bận, nhìn vào thấy cả bếp đổ mồ hôi. Mà xong cùng lúc với một người. Mỗi đơn từ lúc bắt tay tới lúc bưng dài gần gấp ba: từ 0,2 lên khoảng 0,6 giây (0,59; 0,58), phần thêm là đứng đợi lò.
- Một câu nối với bài 07 nếu cần: mỗi đơn lâu gấp ba thì cả mẻ cũng lâu gấp ba, mà đồng hồ thứ hai đếm cả mẻ. Suy ra, chưa chạy tới mức bị cho ra.

### Phần f: khách đông hơn tay (ngắn, là lúc thêm người đúng là thuốc)

Ba quyển, mười hai khách mỗi giây, một người bưng được chừng sáu phần mỗi giây. Đơn cứ dồn: sau 20 giây lag 127 (115). Không ai chết, không gì hỏng, mà nếu cứ vậy thì không có lúc nào hết. Gọi thêm hai người: trong lúc người mới mở bếp và chia lại sổ, lag còn leo tới 224 (167). Đủ ba người rồi mới tụt, 32,1 (20,9) giây sau thì hết dồn. Gọi người lúc nào thì đống đơn còn cao thêm một đoạn nữa rồi mới xuống. Số đỉnh lệch nhau nhiều giữa hai lượt vì máy bận mở bếp lâu hay mau: đừng đọc số đỉnh thành quy luật.

## Ai làm việc gì (viết cho đúng)

- Kafka: giữ sổ, giữ dải, giao lại từ chỗ dải nằm, chia quyển cho người trong nhóm. Nó không biết món đã ra bàn chưa.
- Spring: báo giùm sau mỗi mẻ, hoặc sau mỗi đơn nếu bạn chọn vậy.
- Ứng dụng của bạn: tra sổ "đã bưng", bỏ qua đơn, ghi sổ, đặt lên kệ. Kafka không có tính năng nào trong số này ở bài này.
- Bỏ qua một đơn vẫn là xử lý xong đơn đó: listener trả về êm, Spring báo, dải đi tiếp.

## Giới hạn phải tôn trọng

- Không nói "exactly once", "không bao giờ lặp". Nói được: ở hai chỗ chết đã thử với kệ, khách đều nhận một phần.
- Chưa thử hai bếp cùng nấu một mã đơn một lúc (kiểu chị Hạnh ở bài 07). Hai người cùng tra sổ trước khi ai kịp ghi thì sổ không cản được; đây là suy luận, nếu nói phải nói là chưa thử.
- Chưa thử mất điện cả máy hay hỏng ổ đĩa. Chỉ giết tiến trình bếp.
- Đừng giảng database transaction, khóa nghiệp vụ (bài 16), ghi DB rồi phát event (17), transaction của Kafka (18), dead letter (21), chọn số partition (22). Được nói một câu: làm cho hai việc thành một thì có bài riêng.
- Đừng nói thêm người là vô ích. Nó giúp thật ở hai buổi: đơn chia đều, và khách đông hơn tay.
- Đừng nói lag vô dụng. Lag cho biết còn tồn và đang lên hay xuống.
- Thời gian nấu là giả lập, quán thu nhỏ, máy đang bận. Không suy tốc độ sang cụm khác, không so "ba người nhanh gấp ba" như quy luật, không đọc số lẻ. Nói "chừng ba mươi giây", "hơn mười giây".
- Ở buổi ba người so với bốn người, chênh nửa giây là nhiễu. Nói "bằng nhau".
- Phải nói thật một câu: các cú chết ở phần a, b được đặt đúng chỗ, không phải tình cờ trúng. Chúng cho biết hậu quả của từng chỗ, không cho biết hay gặp tới đâu.
- Tăng số quyển để có chỗ cho người thứ tư: chưa chạy ở bài này, đừng khuyên như thuốc.
- Buổi tắt rồi mở không đơn nào bị hai phần ở cả hai lượt. Đó là may, đừng lấy làm bằng chứng.

## Yêu cầu lời

- Viết như đang kể cho một đồng nghiệp nghe ở quán cà phê. Câu ngắn dài xen kẽ. Đọc thành tiếng phải trôi.
- Có mạch: một chuyện khiến người nghe khó chịu hoặc tò mò, thử cách hiển nhiên, vấp, hiểu ra. Mỗi cảnh trả lời một câu hỏi và mở ra câu hỏi kế.
- Một nhân vật xuyên suốt: Khoa. Cậu hỏi, cậu nghĩ ra cuốn sổ, cậu nghĩ ra chuyện đảo thứ tự, và cậu là người thấy khách nhịn đói vì cuốn sổ của chính mình. Người chịu hậu quả: vị khách của đơn 16, và sáu khách nhận hai phần.
- Gợi ý mạch:
  1. Nối thẳng câu của Khoa. Bạn cho điện tắt đúng lúc cậu vừa đặt tô xuống. Hai tô.
  2. Tắt ở chỗ khác thì sao? Bốn chỗ. Chỉ một chỗ sinh chuyện. So với cách báo trước: hở suốt lúc nấu.
  3. Trả lại kiểu xong mẻ mới báo: sáu khách hai phần. Khoa treo cuốn sổ cạnh cửa bếp, bưng xong ghi mã đơn. Sáu đơn tới lại, bỏ qua cả sáu. Cả quán mừng.
  4. Khoa tự soi: nếu tắt giữa bưng và ghi? Lại dư một. Cậu đảo lại: ghi trước.
  5. Cao trào: khách đơn 16 ngồi đợi. Kafka có giao lại mà. Ai chặn? Cuốn sổ.
  6. Cái kệ đánh số. Hai việc thành một. Câu treo được trả lời, kèm điều kiện.
  7. Nhưng trong lúc cả bếp mải coi sổ thì ngoài kia đơn đã dồn. Một trăm tám mươi mốt đơn. Khách mới bước vào quán sáng đèn vẫn đợi nửa phút. Lag là gì.
  8. Sếp nhìn bảng lag, chạy qua bên trăm đơn. Người đợi lâu nhất ngồi bên ba đơn.
  9. Sếp gọi thêm người. Người thứ hai, thứ ba, thứ tư. Tiệc chú Thịnh. Cái lò.
  10. Lúc thêm người đúng là thuốc. Câu hỏi cần hỏi trước khi gọi người. Móc sang bài 09.
- Ba bản, ba góc mở khác nhau:
  - **A · Hai cái tô.** Mở đúng giây đèn tắt, Khoa vừa buông tay khỏi tô, câu hỏi của cậu thành thật.
  - **B · Khách nhịn đói vì cuốn sổ chống dư.** Mở bằng vị khách đơn 16: Kafka giao đơn này hai lần, sổ ghi "đã bưng", mà bàn trống. Rồi lần ngược.
  - **C · Trăm đơn với ba đơn.** Mở bằng sếp đứng trước bảng số, dồn người qua bên một trăm, trong khi người đợi lâu nhất ngồi bên số ba. Rồi quay về lần cúp điện sinh ra cả hai món nợ. Câu treo của Khoa vẫn phải được chạm tới sớm.
- Món gì, cho ai, là phần truyện. Số đơn, số giây là phần chạy thật, phải nói là quán thu nhỏ.
- Tên cấu hình rất khó nghe. Cả bài không quá ba tên tiếng Anh. Được dùng, mỗi cái giải thích một lần khi vừa cần: lag; idempotent (tùy). Commit, offset, partition, consumer đã giải thích ở bài trước, dùng "báo", "dòng", "quyển", "bếp".
- Đừng để hai chữ "sổ" lẫn nhau: sổ đơn của Kafka thì gọi "quyển", cuốn của Khoa thì gọi một tên riêng, ví dụ "tờ giấy treo cửa" hoặc "cuốn đã bưng", và giữ một tên suốt bài.
- Không đọc bảng. Con số đáng nhớ: đơn mười sáu; sáu khách hai phần; một trăm tám mươi mốt đơn; nửa phút của khách mới; trăm đơn với ba đơn; ba người bằng một người.
- Không nhắc source, repo, lab, README, "video này", "cảnh sau", "như trên hình". Tối đa một câu gần cuối nói có thể tự chạy lại, hướng dẫn ở phần mô tả.
- Rào đón tối đa ba câu cả bài.
- Tránh giọng văn máy: "không chỉ… mà còn", "hãy cùng khám phá", "chìa khóa", dấu gạch ngang nối ý, liệt kê ba thứ cho đủ bộ, câu chốt sáo, câu hỏi tu từ dồn dập.
- Viết số bằng chữ trong lời đọc. Tránh chữ gần âm đứng gần nhau ("sổ" và "số", "kệ" và "kẽ", "bưng" và "bừng"), "từ không" (viết "từ số không"), số đứng sát chữ "một", câu cụt ba bốn chữ.
- Tổng 3.000–3.300 từ (đếm theo dấu cách). 15–16 cảnh.

## Câu cuối, mở sang bài 09 (gửi dữ liệu khi mạng lỗi)

Cả bài này tin một điều: đơn đã nằm trong quyển rồi, nên bếp chết thì còn giao lại được. Còn khúc trước đó thì sao? Khách bấm đặt món, điện thoại xoay vòng vòng, mạng rớt. Đơn đó đã vào quyển chưa? Bấm lại thì sợ thành hai đơn, không bấm thì sợ không có đơn nào. Có thể để chú Thịnh hỏi, chú là người luôn hỏi "vô sổ thật chưa con?". Chỉ đặt câu hỏi, không đoán kết quả. Lưu ý: bấm lại sinh ra một mã đơn mới, thì cái kệ đánh số cũng chịu; được nói một câu, không đi sâu.

## Hình (ghi một dòng mỗi cảnh)

Ít chữ, tối đa 18 từ một khung, không code, không chụp tệp cấu hình. Có sẵn: bếp sáng/tối, cuốn sổ có số dòng, dải đánh dấu, thẻ đơn, bảng tên nhóm, đồng hồ, người, mỗi quyển một màu. Gợi ý:

- Đường đi của một đơn: cầm, nấu, bưng, báo. Bốn tia sét ở bốn chỗ; đoạn nguy hiểm tô đỏ. Báo từng đơn đỏ một khe hẹp (không gán cho quán, quán báo cả mẻ), cách kia đỏ gần hết đường.
- Mặt bàn có ô 11 tới 16, mỗi ô đếm số tô: 2 2 2 2 2 2, rồi 1 1 1 1 1 1, rồi 1 1 1 1 1 2, rồi 1 1 1 1 1 0.
- Cuốn của Khoa giơ tay chặn thẻ 16 do Kafka đưa tới, sau lưng là cái bàn trống.
- Kệ có ô đánh số; tô thứ hai chạm vào ô đã đầy thì không vào được.
- Đường lag thật: dốc lên 45 giây, dốc xuống thoải hơn và dài hơn hẳn. Chấm khách mới bước vào ngay đỉnh.
- Hai cột: trăm thẻ mỏng, ba thẻ mà thẻ đầu dày. Cột trăm cạn trước.
- Ba bếp: một người vã mồ hôi, hai người mở quyển trống. Rồi ba người xếp hàng trước một cái lò.

Dữ liệu để phát lại: `videos/08-lost-or-twice/crash.json`, các sự kiện `MARK`, `ASSIGNED`, `REVOKED`, `SENT`, `START`, `SERVED`, `NOTED`, `SKIP`, `REPORTED`, `POINT`, `LAG`, `TABLE`, `GROUP`. Tên buổi ở README của lab. Mỗi buổi có mốc `ms` riêng trong cùng một đồng hồ; phải trừ mốc đầu buổi.

## Cách ghi

Markdown: dòng đầu `# Tiêu đề video`, rồi `Góc mở: …`. Mỗi cảnh `## N · id-ngan · nhãn ngắn trên hình (tối đa 5 từ) · ten_canh_tieng_anh`, một dòng `Hình: …`, sau đó mỗi nhóm câu đọc là một đoạn riêng.
