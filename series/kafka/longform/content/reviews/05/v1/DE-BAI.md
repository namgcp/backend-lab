# Đề bài — bài 05 "Đọc cấu hình Kafka: đặt ở đâu và giá trị nào có hiệu lực?"

Video tiếng Việt khoảng 13–15 phút, một người kể chuyện (giọng nam, trầm, gần gũi). Người nghe: lập trình viên từng gọi REST API, đã xem bài 01 tới 04. Người ta phải muốn nghe tiếp kể cả khi không nhìn hình.

Đề tài dễ thành bảng tra cứu. Đừng để vậy. Đây là chuyện những người bị một con số ghi sai chỗ làm khổ: anh bếp phụ đứng khoanh tay, ba nhà đặt tiệc được báo "đã nhận" mà quán không hề có đơn.

## Các bài trước đã kể gì (đọc `../../03/v3/FINAL.md` và bản FINAL mới nhất của bài 04, đó là giọng văn chuẩn)

- Bài 01: Kafka là bộ sổ chung; mỗi bên có tên nhóm và dải đánh dấu riêng; tên mới mà không dặn thì chỉ thấy đơn mới; sổ mặc định giữ bảy ngày.
- Bài 02: ba quyển, mỗi quyển một bếp trong nhóm.
- Bài 03: key, thứ tự, bên gửi gom nhiều dòng đi một chuyến, thêm quyển. Có kể: người bếp mới phải đợi năm, sáu giây mới được giao sổ, chưa giải thích vì sao.
- Bài 04: chép cấu hình của bếp kèm tên nhóm nên ứng dụng tích điểm lấy mất đơn; đọc lại là làm lại; có người vào là cả đội chia lại. Nhân vật: chú Thịnh, anh Sơn, Khoa, chị quản lý, sếp, anh đồng nghiệp, và "bạn" là người viết phần mềm.

KHÔNG kể lại những điều trên như điều mới.

Câu treo cuối bài 04: anh đồng nghiệp cũng có một ứng dụng chép từ bếp. Anh sửa tên nhóm trong file, lưu, bật lên. File ghi tên mới rõ ràng mà ứng dụng vẫn xưng tên bếp thì sao? Cái tên nào mới là tên thật, và nhìn vào đâu để biết? Bài 05 phải trả lời đúng câu đó, sớm, bằng phần a. Trước khi viết, mở bản FINAL mới nhất của bài 04 xem câu treo còn như vậy không.

## Người nghe phải mang về được

1. Tệp cấu hình là điều mình mong. Giá trị thật thì hỏi chương trình đang chạy, và hỏi Kafka.
2. Ghi sai tầng hoặc sai một chữ, ứng dụng vẫn chạy như không có gì. Đừng đợi báo lỗi.
3. Một mục khai nhiều nơi thì có nơi thắng: chỗ ghi sát người dùng nó nhất trong code, rồi biến môi trường, rồi tệp.
4. Một giới hạn có thể nằm ở hai cửa. Nới một cửa có khi tệ hơn không nới: lỗi trốn vào chỗ khách không thấy.
5. Con số riêng của một bộ sổ thắng con số chung của cả máy chủ.
6. Địa chỉ trong tệp chỉ là chỗ hỏi đường. Sau đó ứng dụng đi theo địa chỉ Kafka trả lời.

Nếu phải bỏ bớt thì giữ 1, 2, 4. Đó là xương sống.

## Số liệu thật, chỉ được dùng đúng như sau

Hai mươi buổi, chạy hai lượt. Mỗi buổi một bộ sổ mới, một ứng dụng bật mới, chỉ khác đúng chỗ ghi cấu hình. Số chính là lượt 1, trong ngoặc là lượt 2; không có ngoặc là hai lượt giống hệt.

### Phần a: file ghi "tích điểm", ứng dụng xưng "bếp"

Một bếp thật đang cầm cả hai quyển. Ứng dụng tích điểm bật lên, tệp của nó ghi tên nhóm là "tích điểm". Rồi khách gọi 120 đơn.

| Buổi | Tên thật với Kafka | Bếp nấu | Tích điểm nhận |
| --- | --- | --- | --- |
| Chỉ có tệp | tích điểm | 120 | 120 |
| Trong code, chỗ nhận đơn còn cái nhãn chép từ bếp | bếp | 45 | 75 |
| Như trên, dặn thêm "nhãn không phải tên nhóm" | tích điểm | 120 | 120 |
| Máy chủ còn biến môi trường cũ ghi "bếp" | bếp | 45 | 75 |

- "Cái nhãn" là `id` của `@KafkaListener`. Mặc định Spring lấy luôn `id` làm tên nhóm, thắng tên ghi trong tệp. Lời dặn thêm là `idIsGroup = false`.
- Cả hai buổi hỏng không có dòng cảnh báo hay lỗi nào.
- Nhìn vào đâu: (1) danh sách giá trị Kafka client in ra lúc khởi động có dòng `group.id = bep`; (2) hỏi Kafka nhóm "bếp" gồm những ai thì thấy hai thành viên, mỗi bên một quyển, còn nhóm "tích điểm" không có ai.
- Nên kể buổi "nhãn" là chính, biến môi trường để dành phần b hoặc nhắc một câu.

### Phần b: anh bếp phụ đứng khoanh tay

400 đơn chờ sẵn, hai quyển. Bếp chính bắt đầu nấu, mỗi đơn 0,05 giây. Hai giây sau bếp phụ vào cùng nhóm. Con số cần đổi: mỗi lần lật sổ, một bếp ôm về tối đa mấy đơn (`max.poll.records`). Không ai ghi thì là 500, nên bếp chính ôm hết 400 đơn trong một lần.

| Buổi | Giá trị thật | Bếp phụ chờ | Bếp chính / phụ nấu | Xong hết sau |
| --- | --- | --- | --- | --- |
| Không ghi gì | 500 | 18,5 giây (18,4) | 400 / 0 | 20,5 giây (20,5) |
| Ghi 10 đúng chỗ | 10 | 1,1 giây (1,1) | 181 / 219 | 14,4 giây (14,4) |
| Ghi 10 nhầm tầng (mục listener thay vì consumer) | 500 | 18,5 (18,5) | 400 / 0 | 20,5 (20,5) |
| Ghi 10 đúng tầng, thiếu chữ "s" cuối | 500 | 18,5 (18,5) | 400 / 0 | 20,5 (20,5) |
| Ghi 10 ở tầng chung của mọi client | 10 | 1,1 (1,1) | 181 / 219 | 14,4 (14,5) |
| Cùng một tệp hai dòng: mục riêng của Spring ghi 10, phần properties ghi 500 | 500 | 18,6 (18,5) | 400 / 0 | 20,6 (20,5) |
| Tệp ghi 10, biến môi trường cũ ghi 500 | 500 | 18,5 (18,5) | 400 / 0 | 20,5 (20,5) |
| Tệp 500, biến môi trường 500, code ngay chỗ nhận đơn ghi 10 | 10 | 1,1 (1,1) | 181 / 219 | 14,4 (14,4) |

- Bếp phụ chờ vì muốn chia lại sổ thì bếp chính phải làm xong mẻ đang ôm đã. Lúc bếp phụ được giao sổ thì sổ chẳng còn đơn nào. Buổi này tách được nguyên nhân đó: chỉ đổi cỡ mẻ mà thời gian chờ từ 18 giây còn 1 giây.
- Nhầm tầng: không có một dòng log nào nhắc. Thiếu chữ "s": có một dòng cho mỗi bếp, nói cấu hình này được đưa vào mà chưa ai dùng, nhưng ở mức INFO, nằm lẫn với mọi dòng khác. Không phải cảnh báo.
- Trong buổi biến môi trường, hỏi Spring Boot thì nó kể đủ hai nơi khai: biến môi trường 500 đứng trước, tệp 10 đứng sau.
- Chọn hai, ba buổi để kể. Đừng điểm danh cả tám.

### Phần c: ba nhà đặt tiệc (chuyện mạnh nhất, nên là cao trào)

20 khách đặt món, ba khách đính kèm ảnh sơ đồ bàn tiệc, mỗi đơn khoảng 1,5 triệu byte. Ứng dụng gọi gửi rồi trả lời khách ngay, không đợi Kafka xác nhận.

Có ba con số: ứng dụng tự giới hạn lúc gửi (mặc định khoảng 1 triệu byte, `max.request.size`); bộ sổ này có số riêng, khoảng 1 triệu (`max.message.bytes`); tệp của máy chủ Kafka ghi rõ cho tới hơn 4 triệu (`message.max.bytes`).

| Buổi | Khách được báo "đã nhận" | Khách thấy báo lỗi | Đơn trong sổ |
| --- | --- | --- | --- |
| Như cũ | 17 | 3 | 17 |
| Chỉ nới bộ sổ lên 3 triệu | 17 | 3 | 17 |
| Chỉ nới ứng dụng lên 3 triệu | **20** | **0** | **17** |
| Như trên, nhưng ứng dụng đợi Kafka trả lời rồi mới báo khách | 17 | 3 | 17 |
| Nới cả hai | 20 | 0 | 20 |
| Nới ứng dụng, xóa số riêng của bộ sổ | 20 | 0 | 20 |

- Kết quả bất ngờ nhất: sửa một nửa thì tệ hơn chưa sửa. Trước đó ba khách thấy báo lỗi và biết đường gọi điện. Sau khi "sửa", cả hai mươi khách đều thấy "đã nhận", mà ba đơn tiệc không hề vào sổ: đơn 5, 11, 17.
- Vì sao: lúc đầu chính ứng dụng chặn đơn trước khi gửi đi, nên nó biết ngay. Nới ứng dụng rồi thì đơn đi tới Kafka mới bị từ chối; lời từ chối về tới sau khi khách đã được trả lời khoảng một phần trăm giây.
- Có dấu vết: log ứng dụng có ba dòng lỗi, một dòng cho mỗi đơn. Phải nói thật là có, chỉ là khách không thấy và không ai trong chuyện nhìn log.
- Hai câu từ chối khác nhau, và chính nó chỉ ra cửa nào chặn. Ứng dụng chặn: câu lỗi nêu đích danh `max.request.size`. Kafka chặn: câu lỗi nói lớn hơn mức máy chủ chấp nhận, không nói con số nào, ở đâu.
- Tệp máy chủ ghi hơn 4 triệu mà đơn 1,5 triệu vẫn bị từ chối, vì bộ sổ có số riêng. Hỏi Kafka thì nó trả lời kèm nguồn: số của bộ sổ này là số riêng đặt cho bộ sổ; bên dưới là số trong tệp máy chủ; dưới nữa là số mặc định. Nơi thắng đứng đầu. Xóa số riêng đi thì bộ sổ theo số của máy chủ.
- Bếp không phải nới gì mà vẫn đọc được đơn 1,5 triệu byte.

### Phần d: địa chỉ (ngắn, một cảnh, có thể bỏ)

Tệp ghi `kafka:19092`. Cổng đó có thật, gọi vào có người trả lời. Kafka trả lời: từ giờ gặp tôi ở `localhost:19092`. Ứng dụng đi tìm ở chính máy mình, không có ai. 4 khách được báo "đã nhận", 0 đơn trong sổ, lỗi tới sau 10 giây. Đổi sang cửa đúng thì đủ 4 đơn. Ví dụ đời thường: gọi tổng đài đúng số, tổng đài đọc cho mình địa chỉ "ngay nhà bạn đó".

### Phần e: con số không ai ghi (dùng để móc sang bài 06)

- Bếp khai có ba thứ: địa chỉ Kafka, tên nhóm, đọc từ đầu. Lúc khởi động, client in ra 120 giá trị.
- So với một client Kafka trần: `enable.auto.commit` của client trần là true, chạy qua Spring thì là false. Không ai ghi dòng nào về nó. Những chỗ khác còn lại đều do bài này tự khai. Phía gửi thì không khác gì ngoài cái mã máy gửi.

## Giới hạn phải tôn trọng

- 45 và 75 tùy mã đơn rơi vào quyển nào. Nói "bếp chỉ thấy bốn mươi lăm trong một trăm hai mươi đơn", đừng nói lúc nào cũng mất chừng đó.
- Phần b là đơn dồn sẵn 400. Đơn tới lai rai thì bếp chính không ôm một lần nhiều như vậy. Số 10 không phải lời khuyên; chưa đo cái giá của mẻ nhỏ. Đừng nói "đặt 10 thì nhanh hơn" như quy tắc.
- Thứ tự thắng chỉ nói đúng bốn nơi đã thử: trong tệp (mục riêng thua phần properties), biến môi trường, chỗ nhận đơn trong code, và `id` thắng tên nhóm trong tệp. Chưa thử profile, dòng lệnh, config server, tầng chung đụng tầng consumer.
- Phần c không bật nén. Chưa thử sửa cấu hình máy chủ lúc đang chạy.
- Ngoài đời thường để ảnh ở chỗ khác rồi chỉ gửi đường dẫn. Được nhắc như gợi ý, chưa chạy.
- Đợi Kafka trả lời rồi mới báo khách thì khách phải đợi thêm; chưa đo khi Kafka chậm.
- Phần d: 10 giây là do bài đặt ngắn lại; mặc định là 2 phút, chưa chạy thử với mặc định. Chỉ thử ứng dụng trong container; không nói đã thử từ máy ngoài.
- Không giảng commit, AckMode, retry, replica, bảo mật. "Chia lại sổ" thì được, "rebalance" không cần.
- Số giây chỉ để so các buổi cùng phần với nhau, không phải đo hiệu năng.

## Yêu cầu lời

- Viết như đang kể cho một đồng nghiệp nghe ở quán cà phê. Câu ngắn dài xen kẽ. Đọc thành tiếng phải trôi.
- Có mạch: một chuyện khiến người nghe khó chịu hoặc tò mò, thử cách hiển nhiên, vấp, hiểu ra. Mỗi cảnh trả lời một câu hỏi và mở ra câu hỏi kế.
- Gợi ý mạch: cái tên trong file của anh đồng nghiệp (a), Khoa vào phụ mà đứng không (b), rồi ba nhà đặt tiệc (c). Mỗi lần đều quay về một câu hỏi: file ghi vậy, còn cái đang chạy thì sao? Người viết được chọn góc mở khác, ví dụ mở bằng ngày tiệc mà quán không có đơn.
- Tên cấu hình rất khó nghe. Nói bằng việc trước ("mỗi lần ôm về mấy đơn"), đọc tên thật tối đa một lần mỗi cái, cả bài không quá sáu tên. Không đánh vần đường dẫn cấu hình. Tên thật cứ để trên hình.
- Thuật ngữ được dùng, mỗi cái giải thích một lần khi vừa cần: cấu hình (giá trị có hiệu lực), biến môi trường, mặc định, broker (máy chủ Kafka), topic (bộ sổ), consumer group (tên nhóm).
- Không đọc bảng. Con số đáng nhớ: 120 đơn còn 45; 18 giây còn 1 giây; 20 khách "đã nhận" mà sổ có 17; 120 giá trị.
- Không nhắc source, repo, lab, README, "video này", "cảnh sau", "như trên hình". Tối đa một câu gần cuối nói có thể tự chạy lại, hướng dẫn ở phần mô tả.
- Rào đón tối đa ba câu cả bài.
- Tránh giọng văn máy: "không chỉ… mà còn", "hãy cùng khám phá", "chìa khóa", dấu gạch ngang nối ý, liệt kê ba thứ cho đủ bộ, câu chốt sáo, câu hỏi tu từ dồn dập.
- Viết số bằng chữ trong lời đọc. Tránh chữ gần âm đứng gần nhau, "từ không" (viết "từ số không"), số đứng sát chữ "một", câu cụt ba bốn chữ.
- Tổng 3.000–3.300 từ (đếm theo dấu cách). 15–17 cảnh.

## Câu cuối, mở sang bài 06 (commit offset)

Trong 120 giá trị có một dòng không ai ghi mà Spring đã đổi so với Kafka: ai là người dời dải đánh dấu, và dời lúc nào. Gợi ý: bếp đang ôm một mẻ mười đơn, nấu tới đơn thứ sáu thì mất điện. Mở lại, bếp đọc tiếp từ đơn nào? Chỉ đặt câu hỏi; bài 05 chưa chạy tình huống mất điện, không được đoán kết quả.

## Hình (ghi một dòng mỗi cảnh)

Ít chữ, tối đa 18 từ một khung, không code, không chụp tệp cấu hình. Có sẵn: điện thoại đặt món, bếp sáng/tối, cuốn sổ có số dòng, dải đánh dấu, thẻ đơn, bảng tên nhóm, lưới ô, đồng hồ, người, mỗi quyển một màu. Gợi ý:

- Một con số viết trên nhiều tờ giấy dán chồng; tờ trên cùng thắng.
- Hai cánh cửa nối nhau, mỗi cửa một khe cao thấp; phong bì ảnh kẹt ở cửa nào thì thấy ngay.
- Phát lại đúng lượt chạy thật: Khoa đứng chờ 18,5 giây cạnh chồng 400 thẻ của bếp chính; lưới 20 điện thoại đều xanh mà sổ có 17 dòng, ba ô 5, 11, 17 trống.

## Cách ghi

Markdown: dòng đầu `# Tiêu đề video`, rồi `Góc mở: …`. Mỗi cảnh `## N · id-ngan · nhãn ngắn trên hình (tối đa 5 từ) · ten_canh_tieng_anh`, một dòng `Hình: …`, sau đó mỗi nhóm câu đọc là một đoạn riêng.
