# Đề bài — bài 03 "Chọn key thế nào để giữ đúng thứ tự sự kiện?"

Video tiếng Việt khoảng 13–15 phút, một người kể chuyện (giọng nam, trầm, gần gũi). Người nghe: lập trình viên từng gọi REST API, đã xem bài 01 và 02. Người ta phải muốn nghe tiếp kể cả khi không nhìn hình.

## Bài 02 đã kể gì (đọc `../../02/v4/FINAL.md`, đó là giọng văn chuẩn)

Quán có ba bếp mà chỉ một quyển sổ nên hai bếp ngồi không. Mở bộ sổ ba quyển thì nhanh hơn hẳn. Đã dùng: topic, partition ("quyển"), offset ("số dòng"), consumer group, record, key, value, header. Đã nói: ứng dụng đặt món nhìn key để chọn quyển; cùng một key, cùng số quyển thì luôn ra cùng một quyển; giữa hai quyển Kafka không hứa thứ tự; thêm quyển thì phép tính ra khác. Cảnh 15 kể tình huống tưởng tượng đặt / thêm trứng / hủy với key để trống. Bài này là lúc chạy thật tình huống đó.

Câu treo cuối bài 02: "Chọn quyển theo mã đơn thì những dòng của một đơn đi cùng nhau. Nhưng có một công ty gần quán, trưa nào cũng đặt cả trăm suất, và họ đòi suất nào đặt trước phải ra trước. Bạn chọn quyển theo mã công ty thì được thứ tự, nhưng cả trăm suất ấy lại dồn hết vào tay một bếp. Vậy nên lấy cái gì làm key?" Bài 03 phải trả lời đúng câu đó. Nhắc lại bài cũ thật ngắn, người chưa xem vẫn theo được.

## Người nghe phải mang về được

1. Kafka chỉ giữ thứ tự trong một quyển. Key là cách nói: những dòng này phải đi cùng nhau.
2. Câu hỏi để chọn key: những việc nào bắt buộc phải theo thứ tự với nhau? Lấy nhóm nhỏ nhất còn đủ, đừng lấy to hơn.
3. Key to quá thì một quyển phình ra, một bếp ngập, khách lẻ chung quyển bị vạ lây dù không liên quan.
4. Key để trống không phải là chia đều từng dòng. Bên gửi dồn vào một quyển cho đủ một loạt rồi mới đổi quyển.
5. Đang chạy mà thêm quyển thì phần lớn mã đổi chỗ, dòng cũ nằm nguyên. Đơn đang dở có thể bị đọc ngược. Nên tính số quyển từ đầu, hoặc làm hết sổ cũ rồi mới thêm.

## Số liệu thật, chỉ được dùng đúng như sau

Chín buổi trưa giả lập, buổi nào cũng mở một bộ sổ mới ba quyển. Bếp làm mỗi dòng 0,05 giây, tức một bếp nhanh nhất 20 dòng một giây. Chạy hai lượt; số chính là lượt 1, số trong ngoặc là lượt 2. Điều nào hai lượt khác nhau nhiều thì có ghi.

### Phần a: đơn đặt trước, mỗi đơn ba dòng

240 đơn, mỗi đơn đặt, thêm, rồi hủy: 720 dòng, 40 dòng một giây, ba bếp (sức 60 dòng một giây). Dòng "thêm" tới sau dòng "đặt" 0,4 giây, dòng "hủy" sau khoảng 1 giây. Đây là đơn đặt trước: bếp đọc dòng nào thì ghi vào bảng chung, tới giờ mới nhìn bảng mà nấu. Gặp dòng hủy của đơn chưa thấy thì bỏ qua. Cả 240 khách đều hủy, nên nếu mọi thứ đúng thì không món nào được nấu.

| Buổi | Đơn có dòng lạc quyển | Đơn bị làm sai thứ tự | Hủy đọc trước đặt, món vẫn ra |
| --- | --- | --- | --- |
| Key trống, ứng dụng chạy một máy | 39 (26) | 39 (26) | 39 (26) |
| Key trống, ứng dụng chạy ba máy | 180 (163) | 82 (97) | 43 (51) |
| Key là mã đơn, ba máy | 0 (0) | 0 (0) | 0 (0) |

- Không lượt nào báo lỗi. Dòng nào cũng được đọc đúng một lần; sai ở thứ tự, không phải mất dòng.
- Key trống, một máy: 132 dòng đầu vào cùng một quyển, rồi mới đổi. Lượt 1, máy đó ghi liền quyển 0 (132 dòng), quyển 1 (264), quyển 2 (264), rồi lại quyển 1 (60). Lượt 2: quyển 1 (264), quyển 2 (264), quyển 1 (192); quyển 0 không có dòng nào, một bếp ngồi không cả buổi.
- Vì dồn như vậy nên có lúc 142 dòng (146) đợi ở một quyển, khách chờ lâu nhất 7,5 giây (8,1). Dùng mã đơn thì chờ lâu nhất 1,4 giây (0,4).
- Đơn hỏng ở buổi một máy là những đơn nằm vắt qua lúc đổi quyển. Ví dụ lượt 1, đơn 38: đặt ở quyển 0 dòng 93, thêm ở quyển 0 dòng 109, hủy ở quyển 1 dòng 2. Dòng hủy bấm sau dòng đặt 1 giây, nhưng làm xong lúc 3,9 giây, còn dòng đặt tới 5,2 giây mới làm xong. Bếp đọc hủy báo không thấy đơn, bỏ qua; món vẫn ra.
- Ba máy: đơn 42 (lượt 1) đặt ở quyển 0 dòng 74, hủy ở quyển 2 dòng 41. Hủy làm xong trước đặt 0,03 giây, nên chỉ kể là "trước", đừng kể chênh bao lâu.
- 180 đơn lạc quyển mà chỉ 82 đơn sai: lạc quyển chưa chắc sai, sai khi quyển này đang ứ hơn quyển kia.
- Mã đơn: chia 258 / 177 / 285 dòng cho quyển 0 / 1 / 2, hai lượt y hệt.

Số đơn hỏng khi key trống đổi theo từng lượt vì quyển được chọn ngẫu nhiên. Không được kể một con số như thể lần nào cũng vậy.

### Phần b: công ty đặt trăm suất

240 suất trong 6 giây, mỗi suất một dòng, ba bếp, một máy gửi. 100 suất là của công ty (năm tầng), dồn vào khoảng giữa buổi, cứ năm suất thì bốn của công ty. 140 suất của khách lẻ, luôn dùng mã đơn làm key. Chỉ đổi key của công ty.

| Key của công ty | Quyển 0 / 1 / 2 | Công ty chờ lâu nhất | Khách lẻ chung quyển đông nhất | Khách lẻ quyển khác | Xong hết sau |
| --- | --- | --- | --- | --- | --- |
| Mã công ty | 152 / 37 / 51 | 2,9 giây (2,7) | 2,9 giây (2,7) | 0,3 giây (0,2) | 8,6 giây (8,3) |
| Mã đơn | 86 / 59 / 95 | 0,2 giây (0,2) | 0,3 giây (0,2) | 0,2 giây (0,2) | 6,1 giây (6,1) |
| Mã công ty và số tầng | 52 / 95 / 93 | 0,6 giây (0,5) | 0,5 giây (0,4) | 0,5 giây (0,2) | 6,2 giây (6,1) |

- Mã công ty: cả 100 suất vào quyển 0, chung với 52 khách lẻ. Quyển 0 lúc đông nhất có 55 dòng đợi (53), hai quyển kia nhiều nhất 6 (5). Bếp cầm quyển 0 bận 90% buổi; hai bếp kia 22% và 30%. 38 khách lẻ (37) phải chờ quá một giây dù không liên quan gì tới công ty; hai cách kia không khách lẻ nào.
- Hai khách bấm gần như cùng lúc (lượt 1): đơn 171 rơi vào quyển 0, chờ 2,9 giây; đơn 172 bấm sau 0,02 giây, rơi vào quyển 2, chờ chưa tới 0,1 giây. Lượt 2 đơn 171 cũng chờ 2,7 giây.
- Mã đơn: hết ùn, nhưng 29 trong 100 suất của công ty (22) bị một suất đặt sau vượt lên. Ngay trong cùng một tầng cũng có 9 suất (7).
- Mã công ty và số tầng: trong từng tầng không suất nào bị vượt, cả hai lượt. Tính cả công ty thì 44 suất (44) bị suất của tầng khác vượt. Cách này chỉ đúng khi công ty chấp nhận: thứ tự chỉ cần trong từng tầng, vì cơm được mang lên theo tầng.
- Năm tầng không chia đều: tầng 1, 2, 5 vào quyển 1; tầng 3, 4 vào quyển 2; quyển 0 không có tầng nào. Vẫn đủ để hết ùn, nhưng là nhờ hai quyển chia nhau, không phải ba.

### Phần c: thêm quyển khi đang chạy

Key là mã đơn, đơn ba dòng như phần a nhưng khách bấm nhanh gấp đôi: 80 dòng một giây, ba quyển chỉ làm được 60, nên hàng chờ dài ra. Có bốn bếp đứng sẵn, bếp thứ tư chưa có quyển. Sau nửa số dòng (360 trong 720, khoảng giây thứ năm) thì tăng từ ba lên bốn quyển.

| Buổi | Đơn sai thứ tự | Hủy trước đặt, món vẫn ra | Xong hết sau |
| --- | --- | --- | --- |
| Giữ ba quyển | 0 (0) | 0 (0) | 15,6 giây (15,2) |
| Thêm quyển ngay lúc đang chạy | 8 (9) | 8 (8) | 15,6 giây (13,9) |
| Ngừng nhận, làm hết sổ cũ, thêm, nhận lại | 0 (0) | 0 (0) | 16,9 giây (16,7) |

- 180 trong 240 mã đơn đổi quyển, tức ba phần tư. Chỉ 69 mã sang quyển mới; 111 mã còn lại nhảy qua lại giữa ba quyển cũ. Hai lượt giống nhau, vì đây là phép tính cố định; đã kiểm với mọi dòng gửi thật, không dòng nào lệch.
- Bên gửi biết có quyển mới khoảng 1,5 giây sau khi thêm. Đúng lúc đó có 26 đơn (26) đang dở, tức là đã gửi dòng đầu mà chưa gửi dòng cuối. 20 đơn (21) trong số đó có dòng nằm hai quyển, 8 đơn (9) bị làm sai thứ tự.
- Phần lớn đơn sai là nhảy giữa hai quyển cũ, chỉ 2 đơn (2) có dòng hủy ở quyển mới. Ví dụ đơn 151, giống nhau ở cả hai lượt: đặt ở quyển 2 dòng 161, thêm ở quyển 2 dòng 170, hủy ở quyển 1. Hủy được làm trước đặt 2,0 giây (1,5).
- Dòng đã ghi không được dời đi. Các dòng cũ vẫn chờ ở quyển cũ.
- Thêm quyển mà không đỡ ngay: bếp thứ tư 6,4 giây (5,4) sau mới được cầm quyển mới. Trong lúc chia lại, có bếp đã làm xong phần mình vẫn phải đứng chờ tới 3,9 giây (2,8). Lượt 1 cả buổi xong đúng bằng lúc không thêm; lượt 2 sớm hơn 1,3 giây. Không được nói thêm quyển làm nhanh hơn hay chậm hơn.
- Cách an toàn đã thử phải trả giá: khách không đặt được trong 5,6 giây (5,6), gồm lúc làm hết sổ cũ và lúc đợi mọi bên thấy đủ bốn quyển. Mã đơn vẫn đổi quyển y như vậy, 17 đơn (17) có dòng nằm hai quyển, nhưng không đơn nào sai vì sổ cũ đã làm hết.

## Giới hạn phải tôn trọng

- "Đúng thứ tự" ở đây là thứ tự trong một quyển, của các dòng đã ghi vào. KHÔNG hứa đúng thứ tự cho cả topic, cũng không hứa cho mọi cách cấu hình bên gửi. Nhiều máy cùng gửi một key sát nhau thì Kafka giữ thứ tự ghi, không phải thứ tự khách bấm; phần b chỉ có một máy gửi nên không gặp chuyện này.
- Sai thứ tự cần hai điều cùng lúc: các dòng lạc quyển, và có quyển đang ứ. Bài thu nhỏ giờ trưa, khách nhắn cách nhau 0,4 tới 1 giây. Ngoài đời nhắn cách nhau vài phút mà bếp không ứ thì có khi cả tháng không thấy lỗi. Nên nói điều này; nó làm lỗi khó tìm hơn.
- Con số 132 dòng là do dòng trong bài rất ngắn. Bên gửi đổi quyển theo dung lượng (mặc định khoảng 16 nghìn byte), không theo số dòng. Đừng nói "cứ 132 dòng thì đổi quyển" như một quy tắc.
- Trong phần c, các bên được cài để hỏi lại số quyển mỗi 2 giây. Mặc định của Kafka là 5 phút, chưa chạy thử với mặc định. Sau khi thêm, bên gửi còn dùng ba quyển thêm khoảng 1,5 giây.
- Vì sao có bếp phải đứng chờ lúc chia lại quyển: hợp lý là do bếp khác còn làm nốt mẻ đã lấy về, nhưng thí nghiệm không tách riêng điều này. Kể việc xảy ra, đừng kể nguyên nhân như đã chứng minh.
- Phần b, "bị vượt" là xét lúc bếp làm xong. Con số xê dịch theo máy; chỗ chắc chắn là 0 trong cùng một quyển khi một bếp làm lần lượt.
- Bài 02 có cùng chia việc 86 / 59 / 95 khi key là mã đơn, vì cùng 240 mã. Nhưng đừng đem số giây của hai bài so với nhau.
- Mỗi quyển chỉ một bếp trong nhóm đọc, bếp không chết giữa chừng. Không giảng replica, commit, retry, rebalance (chỉ nói "chia lại quyển").
- Chưa chạy, chỉ được nhắc như gợi ý: bảng đơn biết giữ lại dòng hủy tới sớm; mở bộ sổ mới thay vì thêm quyển; nhân viên đổi tầng giữa chừng (key đổi thì mất thứ tự với dòng cũ).
- Số giây chỉ để so các buổi cùng phần với nhau, không phải đo hiệu năng Kafka.

## Yêu cầu lời

- Viết như đang kể cho một đồng nghiệp nghe ở quán cà phê. Câu ngắn dài xen kẽ. Đọc thành tiếng phải trôi.
- Có mạch: một chuyện khiến người nghe khó chịu hoặc tò mò, thử cách hiển nhiên, vấp, hiểu ra. Mỗi cảnh trả lời một câu hỏi và mở ra câu hỏi kế.
- Số liệu nhiều hơn bài 02. Chọn vài con số đáng nhớ, đừng đọc bảng. Không kể đủ chín buổi như điểm danh.
- Thuật ngữ chỉ xuất hiện khi người nghe vừa cần. "Quyển", "số dòng", "key" dùng lại từ bài 02. Tên "partition nóng" nói một lần khi đã thấy hiện tượng.
- Không nhắc source, repo, lab, lệnh, README, "video này", "cảnh sau", "như trên hình". Tối đa một câu gần cuối nói có thể tự chạy lại, hướng dẫn ở phần mô tả.
- Rào đón tối đa ba câu cả bài.
- Tránh giọng văn máy: "không chỉ… mà còn", "hãy cùng khám phá", "chìa khóa", dấu gạch ngang nối ý, liệt kê ba thứ cho đủ bộ, câu chốt sáo, câu hỏi tu từ dồn dập.
- Viết số bằng chữ trong lời đọc. Tránh chữ gần âm đứng gần nhau, "từ không" (viết "từ số không"), số đứng sát chữ "một", câu cụt ba bốn chữ.
- Tổng 3000–3300 từ (đếm theo dấu cách). 14–18 cảnh.
- Câu cuối mở ra bài 04 theo `LONGFORM-PLAN.json`.

## Hình (ghi một dòng mỗi cảnh)

Ít chữ, tối đa 18 từ một khung, không code. Có sẵn: điện thoại đặt món, bếp sáng/tối, cuốn sổ có số dòng, dải đánh dấu, thẻ đơn, thanh tiến độ, lưới ô, đồng hồ, người, ba quyển mỗi quyển một màu. Nên có cảnh phát lại đúng lượt chạy thật: đơn 38 với key trống, quyển 0 phình ra vì công ty, đơn 151 lúc thêm quyển.

## Cách ghi

Markdown: dòng đầu `# Tiêu đề video`, rồi `Góc mở: …`. Mỗi cảnh `## N · id-ngan · nhãn ngắn trên hình (tối đa 5 từ)`, một dòng `Hình: …`, sau đó mỗi nhóm câu đọc là một đoạn riêng.
