# Đề bài — bài 06 "Consumer đọc tiếp từ đâu? Commit offset, auto commit và reset"

Video tiếng Việt khoảng 13–15 phút, một người kể chuyện (giọng nam, trầm, gần gũi). Người nghe: lập trình viên từng gọi REST API, đã xem bài 01 tới 05. Người ta phải muốn nghe tiếp kể cả khi không nhìn hình.

Đề tài dễ thành bài giảng về các chế độ commit. Đừng để vậy. Đây là chuyện một cái dải đánh dấu: ai dời nó, dời lúc nào, và hôm nó biến mất thì mười khách bị bỏ quên.

## Các bài trước đã kể gì (đọc `../../04/v3/FINAL.md` và bản FINAL mới nhất của bài 05, đó là giọng văn chuẩn)

- Bài 01: Kafka là bộ sổ chung; mỗi tên nhóm có dải đánh dấu riêng; tên mới mà không dặn thì chỉ thấy đơn mới; sổ mặc định giữ bảy ngày.
- Bài 02: ba quyển, mỗi quyển một bếp trong nhóm. Bài 03: key, thứ tự, thêm quyển.
- Bài 04: trùng tên nhóm thì bị chia đơn; kéo dải lùi lại là làm lại; "đọc từ đầu" chỉ dành cho cái tên chưa có dải đánh dấu. Kafka chỉ cho kéo dải khi nhóm không còn ai chạy.
- Bài 05: tệp ghi một đằng, máy chạy một nẻo; mẻ của bếp giờ là mười đơn (`max.poll.records`); `enable.auto.commit` của Kafka là bật, qua Spring thành tắt, không ai trong quán ghi dòng đó.

KHÔNG kể lại những điều trên như điều mới. Câu "đọc từ đầu chỉ dành cho tên chưa có dải" đã kể ở bài 04: bài này được nhắc một câu, rồi đi tiếp tới chỗ mới là dải có thể biến mất.

Nhân vật: anh Sơn, Khoa (bếp), chị quản lý, sếp, chú Thịnh (khách), anh đồng nghiệp, và "bạn" là người viết phần mềm.

Câu treo cuối bài 05: bếp đang ôm một mẻ mười đơn, nấu tới đơn thứ sáu thì mất điện. Có điện lại, đọc tiếp từ đơn nào? Bài 06 trả lời đúng câu đó, trong hai, ba cảnh đầu, bằng phần a. Trong FINAL bài 05 (v2), chính Khoa là người hỏi: "em đang ôm một mẻ mười đơn, nấu tới đơn thứ sáu thì mất điện. Có điện lại, em nấu tiếp từ đơn nào anh?", còn bạn há miệng mà không chắc. Vậy người ôm mẻ là Khoa. Trước khi viết, mở bản FINAL mới nhất của bài 05 xem câu treo còn như vậy không.

## Người nghe phải mang về được

1. Có hai vị trí. Đang đọc tới đâu thì nằm trong đầu bếp, mất điện là mất. Đã lưu tới đâu thì nằm bên Kafka. Mở lại chỉ còn cái thứ hai.
2. Lưu sau khi làm xong thì xui lắm là làm lại. Lưu trước khi làm xong thì xui là mất hẳn. Chọn cái nào là chọn mình chịu được chuyện gì.
3. Với Spring, hàm nhận đơn trả về nghĩa là xong. Giao cho người khác rồi trả về ngay là đang nói dối cái dải.
4. `auto.offset.reset` không phải "mỗi lần mở lên thì đọc từ đâu". Kafka chỉ hỏi tới nó khi không có dải, hoặc dải chỉ vào chỗ không còn trong sổ.
5. Dải đánh dấu cũng có hạn. Nhóm vắng người đủ lâu thì Kafka xóa. Dòng cấu hình nằm im cả năm có thể thức dậy đúng hôm quán mở lại sau kỳ nghỉ.

Nếu phải bỏ bớt thì giữ 1, 2, 5. Đó là xương sống.

## Số liệu thật, chỉ được dùng đúng như sau

Hai mươi ba buổi, chạy hai lượt. Số đơn ở mọi buổi giống hệt nhau ở cả hai lượt; chỉ thời gian lệch (ghi lượt 1, trong ngoặc là lượt 2). Mỗi buổi một quyển sổ, một bếp, mẻ tối đa mười đơn. "Mất điện" là giết tiến trình ngay (SIGKILL), "tắt đàng hoàng" là lệnh dừng bình thường (SIGTERM).

### Phần a: mất điện ở đơn thứ sáu của mẻ

Hai mươi đơn chờ sẵn. Mẻ đầu, đơn 1–10, nấu xong. Mẻ thứ hai là đơn 11–20. Bếp nấu xong đơn 15, đang dở đơn 16 thì mất điện. Trong lúc bếp tắt, khách gửi thêm năm đơn, 21–25. Rồi mở lại.

| Buổi | Dải lúc mất điện | Mở lại đọc từ | Nấu hai lần | Không bao giờ nấu |
| --- | --- | --- | --- | --- |
| Mặc định của Spring: hết mẻ mới dời dải | sau đơn 10 | đơn 11 | 11–15 (năm đơn) | không có |
| Dời dải sau từng đơn | sau đơn 15 | đơn 16 | không có | không có |
| Tự báo, báo sau khi nấu xong | sau đơn 15 | đơn 16 | không có | không có |
| Tự báo, báo trước khi nấu | sau đơn 16 | đơn 17 | không có | **đơn 16** |
| Mặc định, tắt đàng hoàng | sau đơn 20 | đơn 21 | không có | không có |

- Tên thật: AckMode BATCH, RECORD, MANUAL_IMMEDIATE. `enable.auto.commit` là false trong cả năm buổi.
- Hai vị trí đo cùng lúc, buổi mặc định: suốt đơn 11 tới 16, bếp báo vị trí đọc kế tiếp là sau đơn 20, còn Kafka giữ dải ở sau đơn 10. Con số đứng yên cả mẻ rồi mới nhảy.
- Trong mẻ đầu tiên, Kafka chưa có dải nào cho nhóm này.
- Dời sau từng đơn thì dải đi theo sát, mỗi đơn một bước. Đơn 16 đang dở vẫn được nấu lại từ đầu.
- Tắt đàng hoàng: bếp không bỏ dở. Nhận lệnh lúc đang nấu đơn 16, nó nấu nốt tới đơn 20, dời dải rồi mới nghỉ, mất khoảng một giây.
- Không buổi nào Kafka biết đơn đã nấu hay chưa. Nó chỉ biết con số bếp gửi tới.

### Phần b: để Kafka client tự lưu (auto commit), và giao việc cho người khác

Một trăm đơn, mỗi đơn 0,1 giây. Mất điện khi đang dở đơn 76. Mở lại có thêm năm đơn 101–105.

| Buổi | Dải lúc tắt | Nấu hai lần | Không bao giờ nấu |
| --- | --- | --- | --- |
| Mặc định của Spring | sau đơn 70 | 71–75 (5 đơn) | không có |
| Bật tự lưu | sau đơn 50 | 51–75 (25 đơn) | không có |
| Bật tự lưu, **tắt đàng hoàng** | sau đơn 50 | **51–80 (30 đơn)** | không có |
| Bếp đưa đơn cho người phụ rồi báo xong ngay, mặc định của Spring | sau đơn 100 | không có | **76–100 (25 đơn)** |
| Như trên, bật tự lưu | sau đơn 100 | không có | **76–100 (25 đơn)** |

- Tự lưu chạy theo nhịp giờ, mặc định 5 giây một lần (`auto.commit.interval.ms`), và chỉ lưu lúc bếp quay lại lật sổ lấy mẻ mới. Lúc đó mẻ trước đã xong, nên dải không bao giờ vượt quá phần đã nấu. Vì vậy tự lưu một mình nó không làm mất đơn trong buổi này.
- **Bất ngờ thứ nhất:** bật tự lưu, tắt đàng hoàng, mà vẫn nấu lại ba mươi đơn. Còn nhiều hơn cả lúc mất điện, vì nó nấu nốt mẻ rồi mới nghỉ mà không ghi lại. Kafka client trần, không qua Spring, đọc mười đơn rồi đóng ngay thì có lưu đủ mười. Qua Spring bản này thì không: Spring trả sổ trước rồi mới đóng, lúc đóng thì trong tay không còn quyển nào để lưu.
- Bếp đưa việc cho người phụ: cả 100 đơn được "nhận xong" trong chưa tới 0,05 giây, còn người phụ mới nấu tới đơn thứ hai thì dải đã ở sau đơn 100. Mất điện ở đơn 76 thì 25 đơn cuối, kể cả đơn đang dở, không ai nấu nữa. Không có dòng lỗi nào.
- Cùng một lỗi, bật tự lưu thì trong khoảng năm giây đầu dải chưa nhúc nhích, sau đó mới nhảy một phát tới 100. Tức là có lúc thử thì thấy an toàn. Chi tiết này để dùng hoặc bỏ.

### Phần c: dòng cấu hình ngủ cả năm (cao trào)

Mười đơn đầu nấu xong, bếp tắt đàng hoàng, dải ở sau đơn 10. Trong lúc đóng cửa, khách gửi đơn 11–20. Rồi mở lại, cùng một cấu hình như trước. Sau đó khách gửi thêm 21–25.

| Buổi | Dặn "từ đầu" (earliest) | Dặn "đơn mới thôi" (latest) |
| --- | --- | --- |
| Nghỉ ngắn, dải còn đó | đọc từ đơn 11, đủ cả | đọc từ đơn 11, đủ cả |
| Nghỉ dài, Kafka đã xóa dải | đọc từ đơn 1, **nấu lại 1–10** | đọc từ đơn 21, **bỏ quên 11–20** |

- **Bất ngờ thứ hai, nên là cao trào:** cùng phần mềm, cùng cấu hình, cùng đơn. Khác nhau đúng một chuyện là đóng cửa bao lâu. Nghỉ ngắn thì hai lời dặn cho kết quả y hệt nhau, nên ghi sai cũng không ai biết.
- Kafka giữ dải của một nhóm không còn ai chạy trong bảy ngày theo mặc định (`offsets.retention.minutes`, 10080 phút, Kafka trả lời kèm giá trị này). Buổi thử rút còn một phút.
- Không có cảnh báo hay lỗi. Chỉ có hai dòng mức INFO: không tìm thấy vị trí đã lưu, và đặt lại vị trí về đâu.

Dải còn mà chỗ nó chỉ đã bị dọn khỏi sổ. Mười đơn đầu nấu xong, nghỉ, khách gửi 11–30, rồi phần trước đơn 21 bị xóa khỏi sổ:

| Lời dặn | Đọc từ | Mất |
| --- | --- | --- |
| earliest | đơn 21 | 11–20: không cứu được, sổ không còn |
| latest | đơn 31 (đơn gửi sau khi mở) | **11–30: có mười đơn 21–30 vẫn nằm trong sổ mà bị bước qua** |
| none | không đọc gì, báo lỗi liên tục, dải đứng yên ở 10 | chưa mất thêm: 21 trở đi vẫn còn trong sổ |

- none với tên hoàn toàn mới: bếp không chịu mở, có dòng lỗi nói không có vị trí và không có lời dặn, bộ phận nhận đơn dừng hẳn.
- none ồn ào nhưng thật thà: nó bắt con người quyết định. Có log lỗi mức ERROR.

### Phần d: ngày đầu tiên của một cái tên (ngắn, có thể bỏ)

Tên mới, dặn "đơn mới thôi". Bếp mở, mười khách gọi cùng lúc, mất điện ở đơn thứ sáu của mẻ đầu tiên, tức là chưa mẻ nào xong.

- Spring mặc định: đọc lại từ đơn 1, nấu lại 1–5, không mất đơn nào. Vì lúc nhận sổ, Spring đã đặt sẵn dải ở đầu.
- Tắt chuyện đặt sẵn đó đi: mở lại đọc từ đơn 11, đơn 6–10 không ai nấu.
- Dùng làm một câu khen Spring nếu mạch cho phép.

### Phần e: đơn không nấu nổi (một, hai câu, để dành bài sau)

Đơn 16 lần nào làm cũng lỗi. Spring thử đúng mười lần trong khoảng bốn giây, ghi một dòng lỗi, rồi bước qua. Nấu tiếp 17–20, dải ở sau đơn 20. Dải nằm sau đơn 20 không có nghĩa là hai mươi đơn đã nấu.

### Phần f: mở lại rồi mà bếp đứng im (để móc sang bài 07)

Buổi mất điện mặc định ở phần a, chạy lại với thời gian chờ mặc định của Kafka client: tính từ lúc bật máy, bếp phải đợi 44,4 giây (44,4) mới được giao sổ, dù trong quán không còn ai khác. Tắt đàng hoàng rồi mở lại thì 0,9 giây (0,8). Vì sao thì bài 07 kể.

## Giới hạn phải tôn trọng

- Các buổi phần a, b rút thời gian Kafka nhận ra bếp chết còn 6 giây. Đừng đọc số giây chờ của các buổi đó.
- Con số 50, 25 đơn, 30 đơn của tự lưu tùy nhịp 5 giây và tốc độ nấu. Nói "buổi này", đừng nói thành quy luật. Điều chắc là: nó lưu thưa hơn, nên làm lại nhiều hơn.
- "Tắt đàng hoàng mà tự lưu không lưu nốt" chỉ nói cho Spring Kafka 4.2.1 với giao thức nhóm classic. Đừng nói mọi bản Spring.
- Năm đơn nấu lại là vì mất điện sau khi xong năm đơn của mẻ. Mẻ lớn hơn thì có thể nhiều hơn; chưa chạy mẻ khác.
- Tắt đàng hoàng trong bài kịp nấu nốt mẻ vì mẻ còn nửa giây việc. Mẻ dài quá thời gian cho phép thì chưa thử. Không hứa "tắt đàng hoàng là an toàn".
- Dời dải sau từng đơn nghe là tốt nhất, nhưng mỗi đơn là một lần hỏi Kafka; chưa đo cái giá. Và vẫn có khe hở: nấu xong mà chưa kịp dời. Buổi này không rơi vào khe đó. Không nói "không bao giờ lặp". Khe đó là phần của bài 08.
- Nghỉ dài chạy với hạn một phút, không phải bảy ngày. Phải nói thật một câu là đã rút ngắn. Trong buổi thử, sổ còn đủ đơn; ngoài đời nghỉ quá bảy ngày thì chính đơn cũ trong sổ cũng có thể đã hết hạn. Đừng nói "nghỉ mười ngày thì earliest nấu lại đủ mọi đơn".
- Hạn giữ tính từ lúc nhóm không còn ai chạy. Bếp đang chạy mà vắng khách thì không phải tình huống đã thử.
- Dọn sổ làm bằng lệnh xóa, không đợi hết hạn.
- Một quyển, một bếp. Không giảng rebalance, session timeout, lag, idempotent, dead letter, transaction. Chỉ được đặt câu hỏi.
- Dải đánh dấu lưu "dòng kế tiếp cần đọc". Trong lời nói "dải nằm sau đơn mười", đừng nói "offset mười là đơn mười".
- Không so tốc độ giữa các buổi.

## Yêu cầu lời

- Viết như đang kể cho một đồng nghiệp nghe ở quán cà phê. Câu ngắn dài xen kẽ. Đọc thành tiếng phải trôi.
- Có mạch: một chuyện khiến người nghe khó chịu hoặc tò mò, thử cách hiển nhiên, vấp, hiểu ra. Mỗi cảnh trả lời một câu hỏi và mở ra câu hỏi kế.
- Một nhân vật xuyên suốt: Khoa, người ôm mẻ và là người đã hỏi. Người chịu hậu quả cuối cùng nên là chú Thịnh. Gợi ý mạch:
  1. Cúp điện, đơn thứ sáu. Có điện lại, bếp nấu lại từ đầu mẻ; năm khách nhận hai phần (a, mặc định).
  2. Vì sao: hai vị trí, một trong đầu bếp, một bên Kafka.
  3. Chị quản lý xót đồ ăn, bảo báo sớm lên. Báo trước khi nấu: cúp điện lần nữa, có một khách không bao giờ có món. Thà dư hay thà thiếu?
  4. Báo sau từng đơn. Êm. Có người bày bật chế độ tự lưu cho khỏe, hoặc giao việc cho người phụ cho nhanh: ba mươi đơn nấu lại dù tắt đàng hoàng, hoặc 25 đơn biến mất (chọn một làm chính, cái kia nhắc ngắn).
  5. Quán nghỉ Tết. Trước giờ đêm nào cũng tắt, sáng mở, chưa sai lần nào. **Khớp với bài 05:** bếp của quán đang dặn "đọc từ đầu", mà bỏ quên đơn chỉ xảy ra với lời dặn "đơn mới thôi". Nên phải có người đổi. Lý do tự nhiên: sau mấy lần nấu trùng, ai đó đổi lời dặn, tưởng vậy là hết nấu lại; tắt mở thử mấy bữa thấy chẳng khác gì, nên để luôn. Mở lại sau kỳ nghỉ thì mười đơn đặt trước cho ngày khai trương, có đơn của chú Thịnh, không ai nấu. Dòng cấu hình thủ phạm nằm đó cả năm.
  6. Sửa cho đúng, rồi chuyện 44 giây.
- Người viết được chọn góc mở khác, ví dụ mở bằng ngày khai trương, chú Thịnh tới lấy đồ mà bếp ngơ ngác.
- "Cả năm", "Tết", "khai trương" là phần truyện. Phần chạy thật phải nói đúng là quán thu nhỏ, hạn rút còn một phút.
- Tên cấu hình rất khó nghe. Nói bằng việc trước, đọc tên thật tối đa một lần mỗi cái, cả bài không quá năm tên. Không đọc BATCH, RECORD, MANUAL_IMMEDIATE như danh sách; tên thật để trên hình.
- Thuật ngữ được dùng, mỗi cái giải thích một lần khi vừa cần: commit (lưu vị trí), offset (số dòng trong sổ), auto commit, `auto.offset.reset` với earliest, latest.
- Không đọc bảng. Con số đáng nhớ: đơn mười sáu và đơn mười một; hai mươi lăm đơn biến mất; ba mươi đơn nấu lại; mười đơn bị bỏ quên sau kỳ nghỉ; bảy ngày; bốn mươi bốn giây.
- Không nhắc source, repo, lab, README, "video này", "cảnh sau", "như trên hình". Tối đa một câu gần cuối nói có thể tự chạy lại, hướng dẫn ở phần mô tả.
- Rào đón tối đa ba câu cả bài.
- Tránh giọng văn máy: "không chỉ… mà còn", "hãy cùng khám phá", "chìa khóa", dấu gạch ngang nối ý, liệt kê ba thứ cho đủ bộ, câu chốt sáo, câu hỏi tu từ dồn dập.
- Viết số bằng chữ trong lời đọc. Tránh chữ gần âm đứng gần nhau, "từ không" (viết "từ số không"), số đứng sát chữ "một", câu cụt ba bốn chữ.
- Tổng 3.000–3.300 từ (đếm theo dấu cách). 15–16 cảnh.

## Câu cuối, mở sang bài 07 (rebalance và xử lý quá lâu)

Cúp điện, có điện lại, bếp mở lên liền. Đơn nằm chờ trong sổ, bếp đứng sẵn, không có ai giành, vậy mà bốn mươi bốn giây sau mới được giao sổ. Kafka đang đợi ai? Có thể nối thêm: nếu nó lâu như vậy mới biết một người đã đi, thì một người còn đứng đó mà nấu quá lâu, nó có tưởng là đi rồi không? Chỉ đặt câu hỏi. Bài 06 chưa chạy tình huống nấu quá lâu, không được đoán kết quả.

## Hình (ghi một dòng mỗi cảnh)

Ít chữ, tối đa 18 từ một khung, không code, không chụp tệp cấu hình. Có sẵn: điện thoại đặt món, bếp sáng/tối, cuốn sổ có số dòng, dải đánh dấu, thẻ đơn, bảng tên nhóm, lưới ô, đồng hồ, người, mỗi quyển một màu. Gợi ý:

- Hai cái mốc trên cùng quyển sổ: ngón tay bếp (đang đọc) ở dòng 20, dải (đã lưu) ở dòng 10. Đèn tắt, ngón tay biến mất, dải còn.
- Phát lại đúng lượt chạy thật: thẻ 11–15 có dấu nấu lần hai; ô 16 trống khi báo trước.
- Khay 100 thẻ trao tay cho người phụ, dải chạy vọt xuống cuối, người phụ mới cầm thẻ thứ hai.
- Tờ lịch bay từng tờ, dải đánh dấu phai dần rồi mất; mười thẻ 11–20 nằm giữa hai mốc mà bếp bước qua.
- Đồng hồ 44 giây cạnh bếp đã sáng đèn.

## Cách ghi

Markdown: dòng đầu `# Tiêu đề video`, rồi `Góc mở: …`. Mỗi cảnh `## N · id-ngan · nhãn ngắn trên hình (tối đa 5 từ) · ten_canh_tieng_anh`, một dòng `Hình: …`, sau đó mỗi nhóm câu đọc là một đoạn riêng.
