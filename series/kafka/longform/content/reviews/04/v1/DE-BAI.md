# Đề bài — bài 04 "Đọc lại dữ liệu, consumer group và cách chia việc"

Video tiếng Việt khoảng 13–15 phút, một người kể chuyện (giọng nam, trầm, gần gũi). Người nghe: lập trình viên từng gọi REST API, đã xem bài 01 tới 03. Người ta phải muốn nghe tiếp kể cả khi không nhìn hình.

## Các bài trước đã kể gì (đọc `../../02/v4/FINAL.md` và bản FINAL mới nhất của bài 03, đó là giọng văn chuẩn)

- Bài 01: một ứng dụng thống kê viết sau vẫn đọc được đơn buổi trưa; mỗi bên xưng một tên (consumer group) và có dải đánh dấu riêng; tên mới toanh mà không dặn thì chỉ thấy đơn mới; đếm sai thì đọc lại; sổ mặc định giữ bảy ngày.
- Bài 02: trong một nhóm, mỗi quyển chỉ một bếp; ba quyển thì bếp thứ tư ngồi không; nhóm khác tên vẫn đọc đủ. Có kể tình huống tưởng tượng ba bếp ba tên khác nhau, một tô phở nấu ba lần.
- Bài 03: key, thứ tự, thêm quyển.

KHÔNG kể lại những điều trên như điều mới; nhắc tối đa một câu khi cần. Bài này đi vào lúc làm sai: mượn tên, kéo dải, tua lại mà quên tắt tin nhắn, và ai mất quyển khi có người vào.

Câu treo cuối bài 03: chị quản lý hỏi trước hôm đó còn bàn nào bị nấu oan không. Bạn định viết một ứng dụng nhỏ lật lại sổ cũ, rồi khựng lại: bếp cũng đang đọc bộ sổ này, lỡ kéo nhầm dải đánh dấu của bếp thì cả quán nấu lại từ đầu tuần à? Bài 04 phải trả lời đúng câu đó, sớm. Trước khi viết, mở bản FINAL mới nhất của bài 03 xem câu treo còn như vậy không.

## Tình huống gợi ý

Tìm ra những khách bị nấu oan rồi, sếp muốn đền bằng điểm, rồi thích quá: tích điểm cho mọi khách, tính cả đơn cũ. Bạn viết ứng dụng tích điểm. Để nhanh, có người chép nguyên file cấu hình của bếp sang, kể cả tên nhóm. Ứng dụng chạy, không báo lỗi. Tối đó, mấy chục khách ngồi chờ món không bao giờ ra. Sửa xong tên thì tới một bản lỗi quên cộng điểm cho bún chả, phải tính lại. Người viết được chọn góc mở khác, miễn dùng đúng số liệu dưới.

## Người nghe phải mang về được

1. Khác việc thì khác tên nhóm. Trùng tên là Kafka coi như người cùng đội và chia đơn ra, không báo lỗi gì.
2. Muốn đọc lại thì xưng tên mới. Bếp không hay biết. Đừng đụng vào dải đánh dấu của bên đang làm việc thật.
3. Đọc lại là làm lại: ứng dụng nhắn tin thì sẽ nhắn lần nữa, cộng điểm thì cộng lần nữa. Kafka không biết đơn nào đã làm rồi.
4. Cách an toàn: tên riêng, chỗ ghi riêng, tắt tin nhắn, so xong mới thay vào. Tua từ một mốc giờ thì lấy mốc sớm hơn lúc hỏng.
5. Có người vào hay ra là cả nhóm chia lại. Người mới có thể có việc còn người cũ mất việc.

## Số liệu thật, chỉ được dùng đúng như sau

Chạy hai lượt; số chính là lượt 1, trong ngoặc là lượt 2. Mỗi phần một bộ sổ mới ba quyển, key là mã đơn. Mỗi bếp, mỗi ứng dụng là một chương trình chạy riêng. Bếp làm mỗi đơn 0,05 giây.

### Phần a: tên mới, lật lại sổ cũ trong lúc bếp đang nấu

Trong sổ có 3.000 đơn cũ, bếp đã làm xong. Buổi tối thêm 480 đơn trong 12 giây, ba bếp nấu. Cùng lúc, ứng dụng mới với tên mới bật lên đọc từ dòng đầu.

- Ứng dụng mới đọc đủ 3.480 đơn (3.480): hết 3.000 đơn cũ trong khoảng 7 giây (gần 8), rồi đọc tiếp đơn mới.
- Bếp nấu đủ 480 đơn, mỗi đơn một lần, không lần nào phải chia lại quyển. Khách chờ lâu nhất chưa tới 0,3 giây; buổi đối chứng không có ai đọc lại cũng vậy, cả hai lượt.
- Đọc lại mất 7 giây là vì ứng dụng được cho chậm lại 1 phần nghìn giây mỗi đơn. Không dùng để khoe Kafka nhanh.

### Phần b: chép cả tên nhóm của bếp

Hai bếp chung tên. Buổi trưa 240 đơn, bếp nấu đủ. Rồi bật ứng dụng tích điểm, tên nhóm y như bếp, trong cấu hình có dặn đọc từ đầu. Buổi tối 240 đơn. Tắt nó đi, thêm 30 đơn khuya.

| | Đơn trưa (240) | Đơn tối (240) | Đơn khuya (30) |
| --- | --- | --- | --- |
| Bếp nấu | 240 (240) | 178 (159) | 30 (30) |
| Tích điểm, trùng tên, nhận | 0 (0) | 62 (81) | đã tắt |

- Trước đó một bếp cầm hai quyển, bếp kia một quyển. Tích điểm vào thì ba chương trình mỗi bên một quyển. Quyển nào về tay tích điểm thì đơn tối trong quyển đó bếp không thấy: 62 đơn (81), của 43 khách (42).
- Không đơn nào cả hai cùng nhận. Không chương trình nào báo lỗi.
- Lượt 1, ba đơn đầu bị lấy: 247 (bánh mì), 249 (bún chả), 250 (cơm tấm). Các đơn sát bên như 248, 251 bếp vẫn nấu bình thường.
- Tích điểm cũng hỏng: đáng lẽ thấy 510 đơn, chỉ thấy 62 (81). Đơn trưa không thấy đơn nào, dù có dặn đọc từ đầu: tên này đã có dải đánh dấu, nên nó đọc tiếp từ chỗ bếp đang dừng.
- Tắt nó đi, bếp cầm lại đủ quyển và nấu 30 đơn khuya, nhưng không quay lại 62 đơn kia. Theo dõi thêm khoảng 15 giây (16) vẫn không. Dải đánh dấu chung đã đi qua chúng.
- Đổi một chỗ là tên nhóm: đọc đủ 510 đơn (510).

### Phần b2: kéo dải đánh dấu của bếp (trả lời câu treo)

Hai bếp nấu xong 240 đơn.

- Bếp đang mở, có lệnh dời dải của bếp về đầu sổ: Kafka từ chối, bếp không nấu lại đơn nào (cả hai lượt).
- Tắt hai bếp, ra lại đúng lệnh đó: Kafka nhận. Mở bếp lên, bếp nấu lại đủ 240 đơn, trong gần 9 giây, dù không khách nào gọi thêm. Cả hai lượt.
- Vậy câu trả lời: có, nấu lại hết thật, nếu làm lúc bếp đóng cửa. Lúc bếp mở thì Kafka chặn.

### Phần c: tính lại điểm

600 đơn, 60 khách, mỗi giây 25 đơn, mỗi đơn đúng ra được một điểm và một tin nhắn. Giữa buổi có người thay bản mới, bản này quên cộng điểm cho bún chả.

- Bản cũ làm 240 đơn (240), bản lỗi làm 360 (360). 108 đơn bún chả không được điểm, 52 trong 60 khách bị thiếu (cả hai lượt). Đã gửi 492 tin nhắn.

| Cách sửa | Đọc lại | Khách còn sai điểm | Tin nhắn gửi ra |
| --- | --- | --- | --- |
| Tên riêng, chỗ riêng, từ lúc tắt bản cũ (lùi thêm 1 giây) | 385 (385) | 0 (0) | 0 |
| Tên riêng, chỗ riêng, từ đầu sổ | 600 (600) | 0 (0) | 0 |
| Tên riêng, chỗ riêng, từ lúc bản lỗi bắt đầu đọc | 290 (299) | 18 (16) | 0 |
| Tua ngay tại chỗ: tên cũ, sổ điểm cũ, tin nhắn vẫn bật | 385 (385) | 58 (58) | 385 (385) |

- Tua tại chỗ làm tệ hơn lúc chưa sửa: từ 52 khách thiếu điểm thành 58 khách thừa điểm. Tổng 877 điểm (877) thay vì 600. 277 tin (277) là báo lần thứ hai cho cùng một đơn, tới 58 khách.
- Ví dụ khách số 36 (hai lượt giống nhau): đúng ra 18 điểm, đang có 15, sau khi tua tại chỗ thành 29, và nhận thêm 14 tin nhắn.
- Vì sao mốc muộn sai: từ lúc tắt bản cũ tới lúc bản lỗi cầm được sổ mất 2,8 giây (2,4). Khách vẫn đặt, 70 đơn (61) nằm chờ rồi về tay bản lỗi. Giờ ghi của chúng sớm hơn lúc bản lỗi bắt đầu đọc, nên lấy mốc đó là bỏ sót; 21 đơn (18) bún chả vẫn mất điểm.
- Tua theo giờ: hỏi Kafka dòng đầu tiên từ giờ đó trở đi, mỗi quyển ra một số dòng khác nhau: 72, 74, 69 (y hệt ở lượt 2). Giờ đây là giờ ghi đơn, do máy bên gửi đóng.
- Lúc ứng dụng còn đang chạy, lệnh tua nhóm của nó cũng bị Kafka từ chối, như với bếp.

### Phần d: một tới bốn bếp vào ba quyển

Khách đặt đều, lần lượt mở bếp một, hai, ba, bốn; rồi cho một bếp đang có việc nghỉ. Lặp 5 lần mỗi lượt với mặc định của Kafka client (kiểu nhóm classic, cách chia range).

- Một bếp cầm cả ba. Hai bếp: 2 và 1. Ba bếp: mỗi người một. Bốn bếp: có một người tay không. Lần nào cũng vậy.
- Người tay không là người CŨ, đang có việc, trong 4 trên 5 lần ở lượt 1 và 5 trên 5 ở lượt 2. Một lần còn lại là người mới. Kafka không theo thứ tự đến trước đến sau: cách chia này xếp theo mã thành viên, mã ấy ngẫu nhiên mỗi lần mở.
- Mỗi lần có người vào, mọi bếp đang cầm sổ đều phải trả sổ lại rồi mới được phát, kể cả khi nhận lại đúng quyển cũ.
- Ví dụ lượt 1, lần 1. Ba bếp: bếp một quyển 1, bếp hai quyển 2, bếp ba quyển 0. Bếp bốn vào: bếp bốn cầm quyển 2, bếp hai tay không. Bếp một nghỉ: bếp hai cầm lại quyển 2, bếp bốn chuyển sang quyển 1.
- Bếp tay không là người dự phòng: có người nghỉ thì chưa tới 1 giây sau đã có sổ, cả 10 lần.
- Không đơn nào sót, không đơn nào nấu hai lần, vì bếp nào cũng tắt đàng hoàng.
- Kafka còn một kiểu nhóm mới hơn, phải tự bật (cách chia uniform). Thử 2 lần mỗi lượt, cả bốn lần: ai đang cầm gì giữ nguyên phần đó, chỉ quyển đổi chủ mới bị lấy, và người thứ tư là người tay không. Nếu nhắc thì tối đa hai câu.

### Phần e: sổ có còn không

600 đơn rải đều 30 ngày, giữ bảy ngày theo mặc định. Nhóm mới đọc từ đầu chỉ được 140 đơn, đúng bảy ngày gần nhất. Dặn đọc từ 30 ngày trước cũng ra đúng 140 đơn, không báo lỗi. Hai lượt giống nhau. Bài 01 đã nói sổ giữ bảy ngày; ở đây chỉ dùng một hai câu, điểm mới là nó im lặng đưa thiếu.

## Giới hạn phải tôn trọng

- 62 hay 81 đơn là tùy quyển nào rơi vào tay ứng dụng trùng tên. Đừng nói "luôn mất một phần ba".
- Phải là trùng tên nhóm VÀ cùng đọc một bộ sổ. Trùng tên mà đọc hai bộ sổ khác nhau thì chưa thử.
- Bếp không bị ảnh hưởng là với vài nghìn dòng. Đọc lại một lượng rất lớn vẫn tốn đĩa và đường mạng của máy chủ Kafka; chưa thử, được nhắc nửa câu.
- Không nói "người mới luôn cướp chỗ" hay "người cũ luôn được giữ". Điều chắc chắn là không có gì bảo đảm chỗ cho người cũ với cách chia mặc định.
- Tin nhắn và sổ điểm là giả lập, không khách thật nào nhận tin. Ứng dụng cố ý không nhớ đơn nào đã cộng. Có thể gợi ý một câu rằng ứng dụng biết nhớ mã đơn thì tua lại cũng không cộng đôi; chưa thử, để bài sau.
- Lấy dữ liệu tính riêng đắp vào chỗ thật được làm bằng phép thay dòng lúc tổng kết, không phải một ứng dụng đang chạy. Kể là "so xong thì thay vào", đừng kể thành một bước Kafka làm hộ.
- Phần e dùng giờ ghi giả và được chỉnh để dọn ngay. Ngoài đời Kafka dọn theo từng khúc, dữ liệu có thể còn lâu hơn bảy ngày một chút. Đừng hứa đúng bảy ngày là xóa.
- Không giảng commit, chết ngang, rebalance (chỉ nói "chia lại quyển"), segment. Không giải thích vì sao Kafka từ chối dời dải ngoài ý "nhóm còn người đang làm".
- Số giây chỉ để so trong cùng một phần, không phải đo hiệu năng Kafka. Không so với số giây của bài khác.

## Yêu cầu lời

- Viết như đang kể cho một đồng nghiệp nghe ở quán cà phê. Câu ngắn dài xen kẽ. Đọc thành tiếng phải trôi.
- Có mạch: một chuyện khiến người nghe khó chịu hoặc tò mò, thử cách hiển nhiên, vấp, hiểu ra. Mỗi cảnh trả lời một câu hỏi và mở ra câu hỏi kế.
- Năm phần số liệu là nhiều. Phần b và c là xương sống; a, b2 kể gọn; d một hoặc hai cảnh; e một hai câu. Đừng đọc bảng.
- Thuật ngữ chỉ xuất hiện khi người nghe vừa cần. "Quyển", "số dòng", "dải đánh dấu", "tên nhóm" dùng lại từ bài trước. "Offset", "consumer group" nhắc một lần để nối với tên thật.
- Không nhắc source, repo, lab, lệnh, README, "video này", "cảnh sau", "như trên hình". Tối đa một câu gần cuối nói có thể tự chạy lại, hướng dẫn ở phần mô tả.
- Rào đón tối đa ba câu cả bài.
- Tránh giọng văn máy: "không chỉ… mà còn", "hãy cùng khám phá", "chìa khóa", dấu gạch ngang nối ý, liệt kê ba thứ cho đủ bộ, câu chốt sáo, câu hỏi tu từ dồn dập.
- Viết số bằng chữ trong lời đọc. Tránh chữ gần âm đứng gần nhau, "từ không" (viết "từ số không"), số đứng sát chữ "một", câu cụt ba bốn chữ. Phần d có "bếp hai cầm quyển hai": đổi cách gọi cho dễ nghe.
- Tổng 3000–3300 từ (đếm theo dấu cách). 15–17 cảnh.
- Câu cuối mở ra bài 05 (giá trị cấu hình nào có hiệu lực). Gợi ý: bạn đã sửa tên nhóm trong file cấu hình, bật lại, mà ứng dụng vẫn xưng tên của bếp. File ghi một đằng, chương trình chạy một nẻo. Vậy cái tên nào mới là tên thật, và xem ở đâu? Đây là tình huống tưởng tượng, bài 04 chưa chạy; không kể như đã thấy.

## Hình (ghi một dòng mỗi cảnh)

Ít chữ, tối đa 18 từ một khung, không code. Có sẵn: điện thoại đặt món, bếp sáng/tối, cuốn sổ có số dòng, dải đánh dấu, thẻ đơn, thanh tiến độ, lưới ô, đồng hồ, người, ba quyển mỗi quyển một màu. Nên có cảnh phát lại đúng lượt chạy thật: lưới 240 đơn tối với 62 ô không ai nấu, bốn bếp trao tay ba quyển ở lần 1, cột điểm của khách số 36 đi từ 15 lên 29 thay vì 18.

## Cách ghi

Markdown: dòng đầu `# Tiêu đề video`, rồi `Góc mở: …`. Mỗi cảnh `## N · id-ngan · nhãn ngắn trên hình (tối đa 5 từ)`, một dòng `Hình: …`, sau đó mỗi nhóm câu đọc là một đoạn riêng.
