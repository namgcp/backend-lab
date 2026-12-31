# Đề bài — bài 10 "Đo rồi chỉnh producer: batch, linger và compression"

Video tiếng Việt khoảng 13–15 phút, một người kể chuyện (giọng nam, trầm, gần gũi). Người nghe: lập trình viên từng gọi REST API, đã xem bài 01 tới 09. Người ta phải muốn nghe tiếp kể cả khi không nhìn hình.

Đề tài dễ thành bảng số đo. Phải là một chuyện: Khoa cầm cái đồng hồ bấm giờ đi tìm con số "đợi bao lâu là vừa". Cậu tìm ra một con số rất đẹp lúc trưa, đem dùng cả ngày, và người trả giá là những khách không có mặt lúc cậu đo.

## Các bài trước đã kể gì (đọc `../../05/v3/FINAL.md`, `../../08/v3/FINAL.md`, đó là giọng văn chuẩn; và bản FINAL mới nhất trong `../../09/`)

- Bài 01–04: Kafka là bộ sổ chung; quyển; cùng key thì cùng quyển. Bài 03 có nhắc một câu: bên gửi muốn gom nhiều dòng đi chung một chuyến nên bám lấy một quyển. Chưa nói gom thế nào, được gì, mất gì.
- Bài 05: hỏi cấu hình đang có hiệu lực. Bài này dùng lại, không giảng lại.
- Bài 06–08: nơi đọc sổ: mẻ, dải, lag, cái lò. Đó là phía **đọc**. Bài này chỉ nói phía **gửi**; đừng để người nghe lẫn "mẻ" của bếp với "chuyến" của người gửi.
- Bài 09: `send` trả về một tờ giấy hẹn, kết quả tới sau; ứng dụng đợi có kết quả rồi mới nói với khách; hết giờ là "không biết"; chống trùng; `acks`.

Các chữ chưa xuất hiện trong lời bài nào: **linger**, **batch** theo nghĩa phía gửi, **nén**, **p99**.

Nhân vật: Khoa, chị quản lý, sếp, anh Sơn, chị Thu (mẹ cô bé đeo cặp, làm ở bệnh viện, hay đặt món khuya), chú Thịnh, chị Hạnh, và "bạn" là người viết phần mềm.

Câu treo cuối bài 09 (theo đề bài 09): lúc mạng về, mười hai đơn kẹt lên chung một chuyến. Sao bình thường mỗi đơn một chuyến? Gom lại có đỡ hơn không, bắt khách đợi bao lâu là vừa? Phải chạm vào ngay cảnh đầu, và trả lời thật trước giữa bài. Nháp `../../09/v2/FINAL.md` lúc viết đề này gọi thư viện Kafka trong ứng dụng là **người đưa thư**, và câu cuối là bạn đẩy cái đồng hồ bấm giờ qua cho Khoa: "để mình đo". Nếu bản được duyệt giữ hai thứ đó thì dùng tiếp; nếu không thì theo bản được duyệt.

## Người nghe phải mang về được

1. Đợi thêm chỉ có ích khi **có người tới kịp để đi chung**. Khách thưa thì bắt đợi bao nhiêu cũng mỗi đơn một chuyến.
2. Lúc đông, chuyến **tự đầy** rồi đi, chẳng đợi hết giờ. Nên con số đợi lớn trông vô hại đúng vào lúc người ta hay đo nhất. Người trả giá là khách lẻ và mấy người chót.
3. Đợi trả lời đơn này rồi mới gửi đơn kế thì không có gì để gom. Lúc đó tăng thời gian đợi là làm chậm thêm.
4. Túi to bớt **chuyến**. Nén bớt **byte**. Hai chuyện khác nhau; đổi cả hai một lúc thì không biết cái nào có công.
5. Đo cho công bằng: bỏ lúc mới mở, mỗi lần đổi một thứ, đo cả lúc vắng, và nhìn người đợi lâu chứ đừng chỉ nhìn trung bình.

Nếu phải bỏ bớt thì giữ 1, 2, 3. Đó là xương sống.

## Số liệu thật, chỉ được dùng đúng như sau

Chạy trọn hai lần. Ngoài ngoặc là lần 1, trong ngoặc là lần 2. Trong mỗi lần, từng buổi được đo lặp hai tới bốn lượt, đổi thứ tự; "a–b" là thấp nhất tới cao nhất. **Bằng chứng chính là số chuyến, số túi, số byte.** Máy chạy nhiều việc khác, nên thời gian chỉ nêu khi khác biệt lớn hơn hẳn dao động.

**Chuyến** là một gói gửi đi. **Túi** là batch: các đơn của cùng một quyển, đóng chung. Thường một chuyến một túi; phần f mới có nhiều túi một chuyến.

Cấu hình có hiệu lực, đọc từ log của chương trình đang chạy. **Mặc định, không ai ghi gì:** `linger.ms` **5**, `batch.size` 16.384 byte, `compression.type` none, tối đa 5 chuyến cùng lúc chưa có hồi âm, `acks=all`, chống trùng bật. (Nhiều bài viết cũ ghi linger mặc định là 0. Bản client dùng ở đây là 5; không cần kể lịch sử.)

**Con đường là giả lập.** Một chương trình Java đứng giữa ứng dụng và Kafka, giữ mỗi gói thêm 20 phần nghìn giây mỗi chiều. Đi về mất bốn phần trăm giây dù chở gì. Đường **dài** nhưng **không hẹp**: chở nặng hay nhẹ cũng lâu như nhau. Phải nói ra một lần trong lời.

### Phần a: khuya, khách lai rai (trả lời nửa đầu câu treo)

Hai mươi khách, cứ một phần tư giây một người.

| Bắt đợi thêm | Số chuyến | Mỗi khách đợi trung bình |
| --- | --- | --- |
| 0 | 20 (20) | 44–48 (44–46) ms |
| 5 ms, mặc định | 20 (20) | 51–53 (50–53) ms |
| 100 ms | **20 (20)** | **146–147 (145–148) ms** |

- Bắt đợi gấp hai mươi lần mặc định mà không bớt được chuyến nào. Ai cũng đứng đợi một người không tới. Đây là câu trả lời cho "sao bình thường mỗi đơn một chuyến": vì trong khoảng đợi đó chẳng có ai khác.

### Phần b: giờ đông, chuyến tự đầy (nửa sau câu treo)

Một nghìn khách trong một giây. Đơn nào cũng nhỏ, chừng hai trăm byte.

| Bắt đợi thêm | Số chuyến | Đợi trung bình |
| --- | --- | --- |
| 0 | 117–121 (116–121) | 60–61 (60–62) ms |
| 5 ms, mặc định | 102–113 (105–113) | 49–56 (49–53) ms |
| 100 ms | **14 (14)**, chuyến đầy chở 73–74 đơn | 82–84 (82–83) ms |

- **Bất ngờ thứ nhất: đợi 0 mà vẫn gom.** Một nghìn đơn chỉ đi chừng một trăm hai chục chuyến. Vì người đưa thư chỉ thả tối đa năm chuyến cùng lúc; năm chuyến còn trên đường thì đơn mới tới phải nằm lại ở quầy, và trong lúc nằm lại thì chúng thành bạn đồng hành.
- Đợi 0 với đợi 5 ở đường dài lúc đông: gần như nhau. Đừng nói 5 nhanh hơn 0; ở một lần chạy thử trước đó hai khoảng này chồng lên nhau.
- Đợi 100: túi đầy sau chừng bảy phần trăm giây là đi, không đợi hết giờ. Bớt chừng tám lần số chuyến, đổi lại trung bình mỗi khách đợi thêm chừng ba phần trăm giây. Đây là một đánh đổi thật, có người sẽ chọn.
- Byte chỉ bớt chừng 5%. Cái lợi của gom ở đây là bớt chuyến. Kafka đỡ mệt bao nhiêu thì chưa đo.

### Phần c: tắt hẳn việc gom (hậu quả lớn, cao trào thứ nhất)

Cũng một nghìn khách đó, đường đó, đặt `batch.size` về 0 để mỗi đơn đi một chuyến.

- **1.000 chuyến (1.000).** Người đầu tiên đợi 0,04 giây. Người thứ một trăm chừng 0,7–0,9 giây. Người thứ năm trăm chừng 4 giây. **Người cuối cùng 7,9–8,0 giây (8,2–8,3).** Để mặc định thì người đợi lâu nhất chừng một phần mười giây (0,08–0,11; lần 2: 0,08–0,09).
- Nhìn từng chuyến thì thấy rõ: năm chuyến đi, im bốn phần trăm giây, năm chuyến nữa. Một nghìn chuyến chia năm, nhân bốn phần trăm giây, ra tám giây. Không có máy nào chậm, chỉ có hàng dài.
- Đây là câu trả lời "gom có đỡ hơn không": lúc đông thì gom là thứ giữ cho quầy khỏi nghẹt, và mặc định đã gom sẵn.

### Phần d: con số đẹp buổi trưa (bất ngờ lớn nhất, cao trào thứ hai)

Trọn một ngày thu nhỏ: một nghìn khách trưa, rồi mười khách khuya tới lẻ từng người. Mặc định so với đợi tối đa **500 ms**.

| | Mặc định | Đợi 500 |
| --- | --- | --- |
| Số chuyến cả ngày | 115–131 (114–128) | **24 (24)** |
| Trung bình cả ngày | 47–52 (47–54) ms | 105–106 (106–115) ms |
| Người đứng giữa (p50) | 46–49 (47–50) ms | 84–85 (84–94) ms |
| Khách khuya, trung bình | 49–61 (53–55) ms | **544–555 (551–552) ms, đủ cả mười người** |

- Nhìn trung bình: bớt chừng năm lần số chuyến, giá là chưa tới một phần mười giây. Ai cũng ký.
- Nhưng không có khách nào "trung bình". Mười khách khuya ai cũng đợi hơn nửa giây, gấp chừng mười lần lúc để mặc định, đêm nào cũng vậy, và chuyến của họ vẫn chở đúng một đơn.
- **Và cả buổi trưa cũng có người chịu: 43 khách cuối cùng**, từ khách thứ 958 tới khách thứ 1.000 (cả sáu lượt đo đều đúng 43 người đó). Khách 957 leo kịp lên chuyến đầy, đợi chừng 0,05 giây. Khách 958 mở một túi mới mà sau lưng chỉ còn bốn mươi hai người, không đủ đầy, thế là cả túi nằm đợi hết nửa giây: chừng 0,55 giây. Hai người bấm cách nhau một phần nghìn giây.
- p99, tức mốc mà chín mươi chín phần trăm khách đợi không quá: mặc định 57–84 (58–107) ms, đợi 500 là **542–544 (544–555) ms**. Trung bình giấu được, p99 không giấu được.
- Nói cho thật: nửa giây thì khách chưa bỏ về. Nhưng nó cộng vào mọi lần bấm, và đúng những người đó chẳng được lợi gì.

### Phần e: chị quản lý nhập hai trăm đơn (hậu quả nhìn thấy, cao trào thứ ba)

Hai trăm đơn đặt trước. Phần nhập được viết kiểu cẩn thận: gửi một đơn, đợi giấy hẹn có chữ, rồi mới gửi đơn kế.

| Bắt đợi thêm | Số chuyến | Xong sau |
| --- | --- | --- |
| 0 | 200 (200) | 9,0 (8,9) giây |
| 5 ms, mặc định | 200 (200) | 10,1 (10,0) giây |
| 100 ms, "để gom cho nhiều" | **200 (200)** | **29,3 (29,3) giây** |
| Mặc định, gửi hết rồi mới đợi đủ hai trăm tờ giấy hẹn | **3 (3)** | **0,05 giây (0,05)** |

- Muốn nhanh hơn nên bắt đợi lâu hơn, kết quả chậm gần gấp ba. Đơn kế chưa hề được gửi thì lấy ai đi chung? Người đợi và người được đợi là cùng một người.
- Sửa cách gọi, không đụng con số nào: từ mười giây còn chưa tới một phần mười giây, vẫn đợi đủ hai trăm câu trả lời. "Đợi" của bài 05 và 09 không mất đi đâu cả.

### Phần f: mười hai quyển (ngắn, có thể bỏ)

Giờ đông, đợi 100, có nén zstd. Một nghìn đơn.

| | Chuyến | Túi | Byte trên đường |
| --- | --- | --- | --- |
| Một quyển | 14 (14–15) | 14 (14–15) | 36,7 KB (36,7–37,1) |
| Mười hai quyển, không ghi key | 14 (14) | 24–26 (24–26) | 39,2–39,8 KB (39,5–40,2) |
| Mười hai quyển, key là khách | **10 (10)** | **120 (120)** | **84,5–84,7 KB** (như nhau) |

- Đoán trước: chia nhiều quyển thì vỡ thành nhiều chuyến. Sai: chuyến không vỡ, **túi** mới vỡ. Mười hai túi nhỏ đi chung một chuyến, mà nén theo từng túi nên byte hơn gấp đôi.
- Chỉ đúng khi mười hai quyển cùng nằm trên một máy Kafka. Nhiều máy thì chưa thử.

### Phần g: túi to với nén, ai có công (cao trào phụ, kiểu phá án)

Đổ hai mươi nghìn đơn cũ một lượt.

| | Chuyến | Byte | Xong sau |
| --- | --- | --- | --- |
| Mặc định | 272 (272) | 4,4 MB | 2,4–2,5 (2,4–2,6) giây |
| Bật cả hai: túi 128 KB và nén zstd | 35 (35) | 0,59 MB | 0,32–0,36 (0,35–0,38) giây |
| Chỉ nén zstd | 275–278 (273–275) | **0,72 MB** | 2,5–2,6 (2,5) giây |
| Chỉ túi 128 KB | **34 (34)** | 4,4 MB | **0,31–0,32 (0,38–0,41) giây** |

- Bật cả hai thì nhanh hơn chừng bảy lần. Ai cũng khen nén. Tách ra: nén một mình **không nhanh hơn chút nào**; nhanh là nhờ túi to. Công của nén là byte: còn chừng một phần sáu.
- Vì sao nén không giúp nhanh ở đây: con đường giả lập dài mà không hẹp. **Đường hẹp thì có thể khác, chưa đo.** Bắt buộc nói câu này nếu kể phần g.
- Trong buổi này nén cũng không bớt chuyến. Không được nói "nén không bao giờ bớt chuyến"; gửi lâu dài thì client học dần tỷ lệ nén và có thể xếp thêm (tài liệu nói vậy, chưa đo).
- gzip và lz4: gzip còn 0,71 MB, lz4 còn 1,08 MB. gzip tốn CPU của máy gửi chừng gấp đôi không nén (cả hai lần chạy). lz4, zstd thì dao động lớn hơn khác biệt, không kết luận.

### Phần h: nén mà to ra (chi tiết vui, ngắn)

Mỗi chuyến chỉ một đơn. Byte cả gói, so với không nén; hai lần chạy giống nhau tới từng byte.

- Lời nhắn ngắn (mã đơn, xong): gzip **to thêm** gần 8%, lz4 gần 6%, zstd hơn 4%. Cái vỏ nặng hơn phần tiết kiệm.
- Đơn thường đi lẻ: zstd bớt 7%, gzip bớt 5%, lz4 to thêm 2%. Cũng đơn đó mà đi chung bảy mươi mấy cái một túi thì bớt 84%. Nén ăn vào chỗ giống nhau giữa các đơn, nên **nén cần gom**.
- Ảnh món (JPEG): xê dịch chưa tới 2%, vì ảnh đã nén sẵn rồi, mà gzip vẫn tốn CPU.

### Phần i: đo sai (ngắn, rất nên có)

Sếp cho đo hai con số: đợi 0 và đợi 10, mười khách mỗi bài. Đo cái nào trước?

| | Lúc ứng dụng vừa mở | Đo lại lần nữa |
| --- | --- | --- |
| Đợi 0 | 60–64 (67–74) ms | **44 (45–48) ms** |
| Đợi 10 | 72–73 (73–78) ms | **55–58 (55–59) ms** |

- Đo 0 trước, 10 sau: 10 thắng, cả sáu lần. Đo 10 trước, 0 sau: 0 thắng đậm, cả sáu lần. Hai cái đều đã chạy rồi mới đo: 0 thắng, cả sáu lần, hơn chừng mười phần nghìn giây, đúng bằng phần bắt đợi thêm.
- Vì khách đầu tiên sau khi mở phải đợi gần 0,2 giây: người đưa thư còn đi hỏi đường, làm quen Kafka. Một người đó kéo cả trung bình của mười người.

## Vậy đợi bao lâu là vừa?

Không có con số. Câu trả lời trung thực, trong phạm vi đã đo: hỏi **trong khoảng đợi đó có ai tới kịp không, và người đang đợi là ai**. Quán giữ mặc định năm phần nghìn giây, vì lúc đông nó đã tự gom, lúc khuya nó gần như không bắt ai chịu. Việc đổ sổ cũ thì không có khách nào đang đợi, nên cho túi to. Đó là lựa chọn của quán, không phải lời khuyên chung.

## Ai làm việc gì (viết cho đúng)

- **Thư viện Kafka trong ứng dụng (client):** đóng đơn vào túi theo quyển, canh giờ, nén, thả chuyến, giữ tối đa năm chuyến chưa hồi âm. Mọi con số trong bài đều chỉnh ở đây.
- **Kafka (broker):** nhận chuyến, ghi, trả lời. Nó không bắt ai đợi để gom.
- **Spring (KafkaTemplate):** chuyển lời dặn trong cấu hình cho client, trả về giấy hẹn.
- **Ứng dụng của bạn:** quyết định gọi `send` rồi đợi từng cái, hay gọi hết rồi mới đợi. Phần e là lỗi ở đây.

## Giới hạn phải tôn trọng

- Không nói "bộ cấu hình tốt nhất", không khuyên con số nào cho hệ thống khác.
- Con đường là giả lập, đi về bốn phần trăm giây. Tỷ lệ "bảy lần", "tám giây" gắn với con đường đó. Đường gần (không thêm trễ) có đo: một nghìn khách đi 158–169 (170–175) chuyến ở mặc định; đợi 0 thì 603–955 (621–936), dao động theo máy. Nếu nhắc thì chỉ nói "nhiều chuyến hơn hẳn", không đọc số của đợi 0.
- Một broker. Không nói nhiều broker, bản sao (bài 13–15).
- Chưa đo sức của Kafka, chưa đo đĩa. Không nói "Kafka nhẹ đi bao nhiêu". Không nói thông lượng tối đa.
- Khách tới đều như kim đồng hồ. Ngoài đời đến từng cụm.
- Đơn do máy sinh, chữ lặp nhiều nên nén tốt. Đơn thật nén bao nhiêu phải đo lại.
- Không giảng `buffer.memory`, `max.block.ms`, partitioner. Không giảng giữ dữ liệu bao lâu (bài 11).
- Không so số giây của bài này với số giây bài 09.

## Yêu cầu lời

- Viết như đang kể cho một đồng nghiệp nghe ở quán cà phê. Câu ngắn dài xen kẽ. Đọc thành tiếng phải trôi.
- Mỗi cảnh trả lời một câu hỏi và mở ra câu hỏi kế.
- Nhân vật xuyên suốt: **Khoa với cái đồng hồ bấm giờ**. Đầu bài cậu tin đo là bấm nút rồi đọc số. Cuối bài cậu hỏi trước: đo ai, lúc nào. Người chịu hậu quả: chị quản lý (hai trăm đơn), khách thứ 958, và chị Thu đặt món khuya sau ca trực.
- **Tránh khuôn "sếp chốt câu sai rồi cảnh sau bác" lặp lại.** Cả bài tối đa một lần sếp chốt. Các lần vấp còn lại phải khác kiểu: Khoa tự nghi con số mình vừa đo; chị quản lý hỏi một câu ngây thơ mà trúng; kết quả đúng nhưng lý do sai (phần g); đoán sai rồi cười (phần f).
- Gợi ý mạch:
  1. Khoa cầm đồng hồ. Mười hai đơn từng đi chung một chuyến, sao đêm nay đơn nào cũng đi một mình?
  2. Khuya: hai mươi khách, hai mươi chuyến. Bắt đợi lâu gấp hai mươi, vẫn hai mươi chuyến.
  3. Chờ một người không tới. Đặt tên cho cái đợi: linger.
  4. Trưa: một nghìn khách. Bắt đợi số không mà vẫn tự gom. Vì sao: năm chuyến đang trên đường.
  5. Thử tắt gom hẳn: người cuối đợi tám giây.
  6. Vậy cho đợi lâu hơn đi: nửa giây. Trưa đo, đẹp. Hai mươi bốn chuyến một ngày.
  7. Khoa khoe con số trung bình. Chị Thu gọi: dạo này máy quán chậm hả em?
  8. Tách trung bình ra từng người. Khuya ai cũng nửa giây.
  9. Khách 957 và khách 958.
  10. Nhìn người đợi lâu: p99. Trả về mặc định.
  11. Chị quản lý nhập hai trăm đơn, chậm. Tăng thời gian đợi cho nó gom: chậm gấp ba.
  12. Người đợi và người được đợi là một. Gửi hết rồi đợi: ba chuyến.
  13. Đổ sổ cũ hai mươi nghìn đơn: túi to với nén, nhanh bảy lần. Ai có công?
  14. Tách ra. Nén bớt chữ, túi bớt chuyến. Lời nhắn ngắn nén xong còn to hơn.
  15. Khoa đo lại từ đầu, và con số thắng thua đổi theo thứ tự đo. Khách đầu tiên.
  16. Quán vắng. "Đợi bao lâu là vừa": hỏi đang đợi ai. Móc sang bài 11.
  Phần f chỉ chen vào nếu còn chỗ. Phần i có thể dời lên sớm, trước cảnh 6, nếu bản đó mở bằng chuyện đo.
- Ba bản, ba góc mở khác nhau:
  - **A · Đợi một người không tới.** Mở lúc khuya: người đưa thư đứng ở cửa với đúng một đơn trên tay, nhìn ra đường xem còn ai đi chung không. Đơn đó của chị Thu.
  - **B · Khách thứ 958.** Mở bằng hai người đứng sát nhau trong hàng trưa, bấm gần như cùng lúc; một người có câu trả lời liền, người kia đợi gấp mười. Máy không hỏng, mạng không rớt. Lần ngược ra con số nửa giây.
  - **C · Hai trăm đơn của chị quản lý.** Mở bằng chị ngồi nhìn thanh tiến độ nhích từng đơn. Khoa chỉnh "cho nhanh", nó chậm gấp ba, chị nhìn cậu. Rồi mới hỏi: gom nghĩa là gì?
  Bản nào cũng phải chạm câu treo của bài 09 trong hai cảnh đầu.
- Khoa, chị quản lý, chị Thu làm gì là phần truyện. Số chuyến, số giây là phần chạy thật, phải nói là quán thu nhỏ, đường tới Kafka kéo dài giả lập.
- Tên tiếng Anh: **linger**, **batch size**, và **p99**. Mỗi cái giải thích một lần khi vừa cần. Tên thuật toán nén tối đa một cái, hoặc chỉ nói "nén". `send` giữ cách gọi của bài 09.
- Gọi cho nhất quán, đừng đổi chữ: **chuyến** (một lần đi), **túi** (các đơn đóng chung), **bắt đợi thêm** (linger). Không dùng "mẻ" cho phía gửi.
- Mili giây rất khó nghe. Nói "năm phần nghìn giây", "một phần mười giây", "nửa giây"; tốt hơn nữa là nói gấp mấy lần.
- Không đọc bảng. Con số đáng nhớ: hai mươi khách hai mươi chuyến; tám giây; hai mươi bốn chuyến; 957 và 958; mười giây thành hai mươi chín giây; ba chuyến.
- Không nhắc source, repo, lab, README, "video này", "cảnh sau", "như trên hình". Tối đa một câu gần cuối nói có thể tự chạy lại, hướng dẫn ở phần mô tả.
- Rào đón tối đa ba câu cả bài: đường dài giả lập; đường hẹp thì nén có thể khác; đừng chép con số.
- Tránh giọng văn máy: "không chỉ… mà còn", "hãy cùng khám phá", "chìa khóa", dấu gạch ngang nối ý, liệt kê ba thứ cho đủ bộ, câu chốt sáo, câu hỏi tu từ dồn dập.
- Viết số bằng chữ trong lời đọc. Tránh chữ gần âm đứng gần nhau ("đơn" và "đợi", "chuyến" và "chuyện", "túi" và "tối"), "từ không" (viết "từ số không"), số đứng sát chữ "một", câu cụt ba bốn chữ.
- Tổng 3.000–3.300 từ (đếm theo dấu cách). 15–16 cảnh.

## Câu cuối, mở sang bài 11 (Kafka giữ dữ liệu bao lâu)

Lúc đổ sổ cũ, Khoa để ý: đơn từ những tuần đầu vẫn còn nguyên trong quyển, đã nấu, đã ăn, đã trả tiền từ lâu mà không ai xé. Nén rồi thì mỗi ngày dày lên ít hơn, nhưng vẫn dày lên. Sếp nhìn chồng quyển hỏi: vậy mình giữ tới bao giờ? Hay Kafka tự dọn, mà dọn thì có hỏi ai không? Chỉ đặt câu hỏi. Không nói bảy ngày, không nói Kafka xóa thế nào, không nói nén làm đĩa nhẹ đi bao nhiêu.

## Hình (ghi một dòng mỗi cảnh)

Ít chữ, tối đa 18 từ một khung, không code, không chụp tệp cấu hình. Có sẵn: điện thoại, quyển có số dòng, thẻ đơn, bếp, đồng hồ, người, người đưa thư. Gợi ý:

- Người đưa thư đứng ở cửa, một thẻ trong túi, đồng hồ chạy, đường vắng.
- Hai mươi chấm trên trục thời gian, mỗi chấm một chuyến; kéo dài khoảng đợi mà các chấm không chạm nhau.
- Giờ đông: năm chuyến trên cầu, thẻ dồn ở quầy, chuyến kế to ra. Phát lại `dong-5`, `dong-100`.
- Tắt gom: cầu có đúng năm chỗ, mỗi chỗ một thẻ; hàng dài ra ngoài cửa; đồng hồ người cuối chạy tới 8.
- Một nghìn chấm khách, chiều cao là thời gian đợi: thấp đều, rồi vọt lên ở khách 958. Mười chấm khuya cao hết. Đường trung bình nằm thấp, không chạm ai trong số họ.
- Thanh tiến độ hai trăm đơn, thẻ đi từng cái; bên cạnh, ba túi đi một lượt.
- Hai cần gạt "túi" và "nén", hai cái đồng hồ đo "chuyến" và "byte"; gạt từng cần thì chỉ một kim nhúc nhích.

Dữ liệu để phát lại: `videos/10-wait-for-the-next/trips.json`. Sự kiện: `OPEN`, `CONFIG`, `LAP_START`, `TRIPS` (mảng `at_ms`, `bags`, `orders`, `bytes`, mỗi phần tử một chuyến, `at_ms` tính từ đầu lượt đo), `LAP_END` (`waits_ms` theo thứ tự khách bấm, `took_ms`, `lines_in_book`), `LOG`, `ROAD`. Tên buổi ở README của lab. Ở các buổi một quyển, đơn đi theo thứ tự bấm nên cộng dồn `orders` là biết khách nào ở chuyến nào. Đếm lại bằng `numbers.py`.

## Cách ghi

Markdown: dòng đầu `# Tiêu đề video`, rồi `Góc mở: …`. Mỗi cảnh `## N · id-ngan · nhãn ngắn trên hình (tối đa 5 từ) · ten_canh_tieng_anh`, một dòng `Hình: …`, sau đó mỗi nhóm câu đọc là một đoạn riêng.
