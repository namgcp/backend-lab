# Đề bài — bài 07 "Consumer đổi người: rebalance và xử lý quá lâu"

Video tiếng Việt khoảng 13–15 phút, một người kể chuyện (giọng nam, trầm, gần gũi). Người nghe: lập trình viên từng gọi REST API, đã xem bài 01 tới 06. Người ta phải muốn nghe tiếp kể cả khi không nhìn hình.

Đề tài dễ thành bài giảng về các loại timeout. Đừng để vậy. Đây là chuyện một cái quán mà Kafka không nhìn thấy người, chỉ nghe thấy tiếng. Người đã đi thì nó còn đợi, người còn đứng đó thì lại bị coi như đã đi.

## Các bài trước đã kể gì (đọc `../../05/v3/FINAL.md` và `../../06/v3/FINAL.md`, đó là giọng văn chuẩn)

- Bài 01: Kafka là bộ sổ chung, mỗi tên nhóm có dải đánh dấu riêng. Bài 02: ba quyển, mỗi quyển một bếp trong nhóm. Bài 03: key, thứ tự.
- Bài 04: trùng tên nhóm thì bị chia đơn.
- Bài 05: quán thứ hai có hai quyển, anh Sơn và Khoa mỗi người một quyển. Khoa từng đứng khoanh tay hơn mười tám giây vì anh Sơn ôm mẻ bốn trăm đơn, phải làm xong mẻ mới trả sổ ra được. Mẻ giờ là mười đơn (`max.poll.records`).
- Bài 06: có hai vị trí, đang đọc và đã lưu. Spring lưu sau mỗi mẻ; cúp điện giữa mẻ thì nấu lại từ đầu mẻ. Cả quán chọn thà dư hơn thiếu.

KHÔNG kể lại những điều trên như điều mới. Chuyện "muốn chia lại thì người đang ôm mẻ phải làm xong đã" đã kể ở bài 05: nhắc một câu rồi đi tiếp.

Nhân vật: anh Sơn, Khoa (bếp), chị quản lý, sếp, chú Thịnh (khách), và "bạn" là người viết phần mềm.

Câu treo cuối bài 06 (bản v3) là của Khoa. Đèn trong quán chớp một cái, tắt rồi sáng lại liền. Khoa bật bếp lên ngay, đơn nằm chờ, trong bếp có mình cậu, vậy mà hơn bốn mươi bốn giây sau mới được giao sổ. Khoa hỏi: nó đang đợi ai vậy anh? Trong bếp có mình em chứ mấy. Rồi hỏi thêm: nếu lâu vậy nó mới biết một người đã đi, thì lỡ em còn đứng đây mà nấu một món lâu quá, nó có tưởng em đi luôn rồi không? Bài 07 trả lời câu đầu trong hai cảnh đầu (phần a), câu sau là cao trào (phần c).

## Người nghe phải mang về được

1. Kafka không thấy bếp, nó chỉ nghe tiếng báo "em còn đây". Chết đột ngột thì tên còn nằm trong nhóm tới khi hết hạn. Người mở lại là một người mới, không phải người cũ quay về.
2. Đổi người thì ai phải ngừng tay? Theo cách chia mặc định: tất cả, kể cả người không liên quan. Có cách chia khác để người đang làm cứ làm.
3. Tiếng báo và việc nấu là hai chuyện. Tiếng báo vẫn đều mà việc đứng một chỗ thì vẫn bị cho ra, và chính ứng dụng của bếp tự xin ra.
4. Việc lâu hơn giới hạn thì không phải trễ, mà là không thấy lúc nào xong: nấu đi nấu lại, chuyền tay. Phải tính thời gian cả mẻ, không tính một đơn.
5. Mọi con số chờ đều là đánh đổi: ngắn thì vội vàng đổi người, dài thì lâu mới biết.

Nếu phải bỏ bớt thì giữ 1, 3, 4. Đó là xương sống.

## Số liệu thật, chỉ được dùng đúng như sau

Mười tám buổi chạy trọn hai lượt, cộng một buổi nhỏ chạy riêng hai lần (mở lại trễ hai mươi giây). Số giây ghi lượt 1, trong ngoặc là lượt 2. Mỗi bếp là một ứng dụng Spring Boot riêng. "Cúp điện" là giết tiến trình ngay (SIGKILL), "tắt đàng hoàng" là SIGTERM. Đơn thường nấu 0,1 giây. "Quyển nằm không" là khoảng dài nhất giữa hai lần có người bắt đầu một đơn của quyển đó.

Cấu hình chung, trừ khi nói khác: group protocol `classic`; assignor mặc định, Kafka báo là `range`; AckMode BATCH; `enable.auto.commit=false`; `session.timeout.ms` 45 giây; `heartbeat.interval.ms` 3 giây; `max.poll.interval.ms` 5 phút; mẻ tối đa mười đơn; mỗi bếp một luồng.

### Phần a: Kafka đang đợi ai? (trả lời câu treo)

Một quyển, một mình Khoa. Cúp điện rồi mở lại.

| Buổi | Khoa phải đợi từ lúc mở lại | Tính từ lúc cúp điện |
| --- | --- | --- |
| Mở lại liền | 44,6 giây (44,9) | 44,6 (44,9) |
| Hai mươi giây sau mới mở | **24,6 giây (24,6)** | 44,6 (44,6) |

- Hỏi Kafka trong lúc Khoa đợi, nhóm có những ai: **hai người**. Khoa cũ, đã chết, vẫn đứng tên cầm quyển sổ. Khoa mới, tay không. Hai mã thành viên khác nhau. Khoa cũ biến khỏi danh sách thì Khoa mới mới được giao sổ.
- Vậy Kafka đang đợi chính Khoa. Khoa của trước lúc cúp điện.
- Bếp ba giây báo một tiếng (heartbeat). Kafka cho hạn bốn mươi lăm giây, **đếm từ lần cuối nó nghe tin người cũ, không phải từ lúc người mới mở bếp lên**. Cho nên "hơn bốn mươi bốn giây" chỉ đúng khi tắt rồi mở lại liền. Tắt càng lâu thì lúc mở lên đợi càng ít; tắt quá hạn rồi mới mở thì theo cơ chế này không còn ai để đợi, nhưng buổi đó chưa chạy.
- Hai buổi trên đặt cạnh nhau là cách giải thích gọn nhất: hai cái đồng hồ bắt đầu ở hai chỗ khác nhau mà cùng hết ở một chỗ.

### Phần b: người kế bên có bị vạ lây không?

Hai quyển, anh Sơn một, Khoa một. Khách gọi đều, mỗi giây một đơn cho mỗi quyển. Khoa cúp điện.

| Buổi | Quyển của Khoa nằm không | Quyển của anh Sơn nằm không |
| --- | --- | --- |
| Khoa không mở lại | 46,6 giây (46,5), rồi anh Sơn nhận | anh Sơn vẫn nấu |
| Khoa mở lại liền | 45,2 (45,2) | **41,9 (41,9)** |
| Khoa mở lại liền, cách chia hợp tác | 45,2 (45,2) | 1,1 (1,2), tức là không nghỉ |
| Khoa mở lại liền, có bảng tên cố định | 3,0 (3,0) | 1,1 (1,1), không nghỉ |
| Khoa tắt đàng hoàng, không quay lại | 1,7 (1,6), anh Sơn nhận | 1,1 (1,1) |
| Bảng tên cố định, tắt đàng hoàng, không quay lại | **46,5 (47,0)** | anh Sơn vẫn nấu |

- **Bất ngờ thứ nhất:** Khoa chết mà không ai làm gì thì anh Sơn vẫn nấu quyển của mình. Khoa sốt sắng mở lại liền thì **anh Sơn cũng phải đứng** gần bốn mươi hai giây. Vì có người mới xin vào, Kafka phải chia lại. Cách chia mặc định bắt mọi người trả hết sổ rồi mới chia. Anh Sơn trả sổ 3,6 giây (3,8) sau cú cúp điện, rồi đứng đợi cùng Khoa mới, đợi Khoa cũ. Ba mươi sáu khách của quyển anh Sơn phải chờ hơn năm giây, dù anh chẳng dính gì tới cú cúp điện.
- Cách chia hợp tác (`CooperativeStickyAssignor`): ai đang cầm quyển nào thì cứ nấu tiếp, chỉ quyển cần đổi chủ mới phải buông. Quyển của Khoa vẫn phải đợi như cũ.
- Bảng tên cố định (`group.instance.id`, trong nghề gọi static membership): Khoa mở lại với đúng bảng tên thì Kafka coi là người cũ, trả đúng quyển cũ, không chia lại, anh Sơn không hay biết. Cái giá: Khoa đeo bảng tên mà về hẳn, dù tắt đàng hoàng, quyển của cậu vẫn nằm không gần 47 giây.
- Tắt đàng hoàng (không bảng tên) thì ứng dụng tự xin ra, nên giao lại trong khoảng một giây.
- Buổi "không mở lại" và "bảng tên, về hẳn": quyển anh Sơn có lúc trống 4,3 (tới 4,8) giây. Đó là lúc anh vừa nhận thêm quyển của Khoa và dọn đống đơn dồn trong đó trước, không phải bị ngừng để chia lại. Đừng đọc số này.

### Phần b2: vậy hạ hạn chờ xuống cho nhanh?

- Hạ 45 giây còn 6: Khoa chết, quyển của cậu nằm không 7,6 giây (7,6) thay vì hơn 46.
- Nhưng cũng hạn đó, máy của Khoa đứng hình mười hai giây rồi chạy tiếp (tiến trình bị đóng băng, tiếng báo cũng im). Sau 5,1 giây (4,6) anh Sơn đã được giao sổ và nấu đơn Khoa đang dở. Khoa tỉnh lại, không biết gì, nấu nốt món đó. **Một khách, hai phần.** Lúc Khoa báo xong thì Kafka từ chối: không biết người này là ai. Có một dòng lỗi.
- Cùng cú đứng hình đó với hạn 45 giây: không ai đổi sổ, một khách một phần.

### Phần c: còn đứng đó mà nấu quá lâu (cao trào)

Có một giới hạn thứ hai, `max.poll.interval.ms`: từ lần lật sổ lấy mẻ này tới lần lật sổ kế tiếp không được lâu hơn chừng đó. Mặc định năm phút. **Buổi thử rút còn mười giây.**

Quyển của Khoa có một mẻ năm đơn, giữa mẻ là một món nấu mười lăm giây. Anh Sơn vẫn nấu quyển của mình.

Dòng thời gian, tính từ lúc Khoa bắt tay vào món lâu (hai lượt lệch nhau khoảng 0,1 giây ở các mốc này):

| Giây | Chuyện |
| --- | --- |
| 1,5 · 4,5 · 7,6 | Khoa vẫn báo "em còn đây", Kafka vẫn trả lời bình thường |
| 9,5 | Quá mười giây từ lần lật sổ. Chính ứng dụng của Khoa gửi lời xin ra khỏi nhóm. Khoa đang nấu, không hay biết |
| 10,9 | Anh Sơn được giao thêm quyển đó, bắt đầu nấu **cùng món đó** |
| 14,9 | Khoa nấu xong. Nấu luôn hai đơn đứng sau trong mẻ, rồi báo. Bị từ chối, sổ không còn là của cậu. Khoa xin vào lại, đứng đợi |
| 20,8 | Tới lượt anh Sơn quá mười giây. Ứng dụng của anh cũng xin ra |
| 21,5 | Khoa ôm cả hai quyển, nấu lại món đó từ đầu |
| 25,9 | Anh Sơn xong phần thứ hai. Bị từ chối |
| … | cứ vậy |

- **Bất ngờ thứ hai, nên là cao trào:** nhìn bảy mươi lăm giây thì món đó đã được bắt tay vào **tám lần**, nấu xong **sáu lần**, và dải đánh dấu vẫn chưa qua được nó. Hai lượt ra đúng cùng con số. Không thấy dấu hiệu nó sẽ tự dừng.
- Hai đơn đứng sau món đó trong mẻ cũng bị nấu sáu lần.
- Lây sang quyển kia: người nào còn trong nhóm thì ôm cả hai quyển, rồi cũng kẹt ở món đó. Lúc ngưng nhìn, **36 khách** của quyển anh Sơn chưa ai đụng tới. Có đơn của quyển đó bị nấu tới bốn lần.
- Suốt buổi không có dòng nào mức ERROR. Có bảy dòng cảnh báo mức WARN, nói rằng quá lâu không quay lại lấy đơn. Chuyện báo xong bị từ chối chỉ là dòng INFO. Spring không dừng bếp, cứ cho xin vào nhóm lại.
- Heartbeat chạy ở một luồng riêng, nên vẫn đều khi luồng nấu đang bận. Vì vậy mới cần cái đồng hồ thứ hai.

Sửa: nới giới hạn thành ba mươi giây, chạy lại, mỗi đơn đúng một lần, không ai rời nhóm.

### Phần d: không món nào lâu mà vẫn bị (nên có, ngắn)

Giới hạn vẫn mười giây. Mười đơn, đơn nào cũng chỉ một giây rưỡi, về chung một mẻ. Cả mẻ là mười lăm giây.

| Buổi | Kết quả |
| --- | --- |
| Mẻ mười | nhìn 45 giây: đơn nào cũng nấu xong ba tới năm lần, chưa lưu được dòng nào |
| Mẻ ba | mỗi đơn một lần, không ai rời nhóm |
| Mẻ mười, dời dải sau từng đơn (bài 06) | vẫn bị cho ra một lần, đơn thứ bảy nấu hai lần, rồi đi hết |

- Đồng hồ này đếm cả mẻ, không đếm một đơn.
- Dời dải sau từng đơn không tránh được chuyện bị cho ra, nhưng buổi này không luẩn quẩn vì đơn nào xong là giữ được đơn đó.

### Phần e: gọi thêm người giữa giờ (ngắn, có thể gộp vào phần b)

Ba quyển: anh Sơn hai, Khoa một. Khoa đang dở một món mười lăm giây thì có người thứ ba vào. Giới hạn nấu lâu để mặc định năm phút.

- Chia mặc định: anh Sơn trả cả hai quyển rồi **đứng không gần mười một giây** (10,9; 10,9), đợi Khoa xong món. Chia xong, Khoa cũng phải đổi sang quyển khác.
- Chia hợp tác: anh Sơn nấu tiếp trong lúc đợi; quyển anh giữ lại không nghỉ (0,7 giây là nhịp khách gọi), quyển đổi chủ nghỉ 3,3 giây (3,5). Khoa giữ nguyên quyển của mình.
- Người mới thì cách nào cũng phải đợi Khoa xong món: 15,0 giây (15,0) và 18,0 giây (18,2).
- Người mới về, tắt đàng hoàng: không quyển nào nghỉ quá 2,4 giây.
- Cái giá của việc nới giới hạn nằm ở đây: Kafka chịu đợi người đang nấu, nên với cách chia mặc định cả nhóm phải đợi theo.

### Phần f: thêm tay trong một bếp (một, hai câu, có thể bỏ)

Một ứng dụng, ba quyển, `concurrency` của Spring là 1, 3, 4. Kafka thấy một, ba, bốn thành viên. Lúc đông nhất nấu cùng lúc một, ba, ba đơn. Người thứ tư đứng không vì hết sổ.

## Giới hạn phải tôn trọng

- Không suy số giây sang cụm khác. Nói "buổi này", "quán thu nhỏ". Điều chắc là ai đợi ai, không phải đợi mấy giây.
- Đừng nói "bếp chết thì mở lại phải đợi bốn mươi lăm giây" như quy luật. Phải gắn với "mở lại liền", và với hạn mặc định của bản client này.
- Phải nói thật một câu: năm phút đã rút còn mười giây, món lâu là mười lăm giây. Chưa chạy với năm phút.
- "Sáu lần" là trong bảy mươi lăm giây nhìn. Đừng nói "mãi mãi" như điều đã đo; nói được là "không thấy dừng".
- Chỉ thử giao thức nhóm `classic`. Kafka có giao thức mới hơn, chưa chạy; không nói gì về nó hoặc nói đúng một câu là chưa thử.
- Bài này chỉ chạy cách chia hợp tác trên nhóm mới tinh. Chưa thử đổi trên một nhóm đang chạy. Đừng nói "đổi một dòng là xong".
- Đừng hứa cách chia hợp tác giúp quyển của người chết được giao sớm hơn. Nó không giúp.
- Đừng khuyên con số cụ thể. Sáu, mười, ba mươi giây và mẻ ba chỉ là số của buổi thử.
- Nới giới hạn chữa được món mười lăm giây. Nó cũng làm chậm việc nhận ra một bếp bị kẹt thật; điều này suy từ cách đồng hồ hoạt động, chưa chạy buổi bếp kẹt hẳn.
- "Đứng hình" là đóng băng tiến trình, giả lập một cái máy bị treo rồi chạy tiếp. Không quy cho nguyên nhân cụ thể nào.
- Ở các buổi cúp điện phần b không đơn nào bị nấu lặp vì cú tắt không rơi vào giữa đơn. Đừng dùng nó để nói cúp điện là không lặp. Đó là phần của bài 08.
- Không so tốc độ. Không giảng lag, idempotent, dead letter, transaction. Phần "lặp vì chết giữa chừng" chỉ được đặt câu hỏi.

## Yêu cầu lời

- Viết như đang kể cho một đồng nghiệp nghe ở quán cà phê. Câu ngắn dài xen kẽ. Đọc thành tiếng phải trôi.
- Có mạch: một chuyện khiến người nghe khó chịu hoặc tò mò, thử cách hiển nhiên, vấp, hiểu ra. Mỗi cảnh trả lời một câu hỏi và mở ra câu hỏi kế.
- Một nhân vật xuyên suốt: Khoa, người đã hỏi cả hai câu. Người chịu hậu quả là anh Sơn (đứng không oan) và chú Thịnh (người đặt món nấu lâu). Gợi ý mạch:
  1. Đèn chớp, bốn mươi bốn giây. Bạn hỏi Kafka trong nhóm có ai. Có hai Khoa.
  2. Vì sao: Kafka chỉ nghe tiếng báo, người chết không kịp chào. Thử tắt hai mươi giây rồi mới mở, Khoa chỉ đợi thêm hai mươi bốn giây: đồng hồ chạy từ tiếng báo cuối.
  3. Hôm sau đông khách, có anh Sơn đứng cạnh. Bếp của Khoa lại tắt ngang. Khoa mở lại thật nhanh, và anh Sơn cũng đứng khoanh tay theo. Sốt sắng mà hại cả hai.
  4. Để người đang nấu khỏi buông sổ (chia hợp tác), rồi bảng tên cố định; cái giá của bảng tên.
  5. Sếp sốt ruột: hạ hạn chờ xuống sáu giây. Máy Khoa đứng hình một lát, một khách nhận hai phần. Trả lại như cũ.
  6. Tưởng yên. Chú Thịnh đặt một nồi nấu rất lâu. Khoa vẫn đứng đó, vẫn báo đều. Rồi hai người thay nhau nấu cùng một nồi.
  7. Bếp bưng ra nồi thứ sáu, dải vẫn đứng yên, và ba mươi sáu khách khác chưa có gì.
  8. Nhìn ra đồng hồ thứ hai. Nới giờ. Rồi mẻ mười món nhỏ cũng dính y vậy: đếm cả mẻ.
  9. Trả lời Khoa, mở câu hỏi mới.
- Người viết được chọn góc mở khác, ví dụ mở bằng chú Thịnh ngồi trước nồi thứ ba trong khi bếp đang bưng ra nồi thứ tư. Nhưng câu treo bốn mươi bốn giây phải được trả lời sớm.
- Món gì, cho ai, là phần truyện. Số lần, số giây là phần chạy thật, phải nói là quán thu nhỏ. Mười lăm giây trong buổi thử có thể ví với một nồi nấu lâu ngoài đời, miễn nói rõ đã thu nhỏ.
- Con số của bài 06 và bài này là hai buổi chạy khác nhau, cùng một tình huống: chỉ nói "hơn bốn mươi bốn giây".
- Tên cấu hình rất khó nghe. Nói bằng việc trước, đọc tên thật tối đa một lần mỗi cái, cả bài không quá năm tên. Tên thật để trên hình.
- Thuật ngữ được dùng, mỗi cái giải thích một lần khi vừa cần: rebalance (chia lại sổ), heartbeat (tiếng báo còn đây), session timeout, max poll interval, static membership. Bỏ bớt nếu mạch không cần.
- Không đọc bảng, không đọc dòng thời gian từng mốc. Con số đáng nhớ: hai Khoa; bốn mươi lăm giây; anh Sơn đứng gần bốn mươi hai giây; một khách hai phần; sáu lần nấu xong; ba mươi sáu khách; năm phút.
- Không nhắc source, repo, lab, README, "video này", "cảnh sau", "như trên hình". Tối đa một câu gần cuối nói có thể tự chạy lại, hướng dẫn ở phần mô tả.
- Rào đón tối đa ba câu cả bài.
- Tránh giọng văn máy: "không chỉ… mà còn", "hãy cùng khám phá", "chìa khóa", dấu gạch ngang nối ý, liệt kê ba thứ cho đủ bộ, câu chốt sáo, câu hỏi tu từ dồn dập.
- Viết số bằng chữ trong lời đọc. Tránh chữ gần âm đứng gần nhau ("sổ" và "số", "chia" và "chìa"), "từ không" (viết "từ số không"), số đứng sát chữ "một", câu cụt ba bốn chữ.
- Tổng 3.000–3.300 từ (đếm theo dấu cách). 15–16 cảnh.

## Câu cuối, mở sang bài 08 (crash, lặp, mất và đơn dồn đống)

Cả bài này là chuyện ai cầm sổ. Còn cái nồi thì sao? Khoa nấu xong, bưng ra cho khách rồi, chưa kịp báo thì cúp điện. Người nhận sổ sau đó đâu có biết. Có cách nào để không dư, cũng không thiếu không? Có thể nối thêm: trong bốn mươi mấy giây không ai cầm sổ, đơn cứ dồn lại; có người rồi thì bao lâu mới dọn xong, gọi thêm người có nhanh hơn không? Chỉ đặt câu hỏi, chọn một câu làm chính. Không đoán kết quả.

## Hình (ghi một dòng mỗi cảnh)

Ít chữ, tối đa 18 từ một khung, không code, không chụp tệp cấu hình. Có sẵn: điện thoại đặt món, bếp sáng/tối, cuốn sổ có số dòng, dải đánh dấu, thẻ đơn, bảng tên nhóm, lưới ô, đồng hồ, người, mỗi quyển một màu. Gợi ý:

- Danh sách nhóm của Kafka có hai dòng Khoa: một cái bóng mờ ôm sổ, một người thật tay không.
- Tiếng báo là các chấm đập đều ba giây một. Chấm cuối cùng, rồi một thanh 45 giây chạy cạn. Hai thanh đặt chồng: mở lại liền và mở lại sau 20 giây, cùng hết ở một vạch.
- Dòng thời gian hai hàng (quyển của Sơn, quyển của Khoa), đoạn có người cầm tô màu, đoạn trống để xám. Phát lại đúng lượt thật; đặt cạnh nhau ba kiểu: mặc định, hợp tác, bảng tên.
- Hai đồng hồ cạnh nhau trên một bếp: chấm báo đều đều, còn vòng mười giây thì đầy dần rồi đỏ.
- Nồi chuyền tay: bộ đếm nồi xong 1 tới 6, dải đánh dấu đứng yên trước dòng đó, hàng thẻ của quyển kia dài tới 36.
- Mẻ mười thẻ nhỏ xếp vào thanh mười giây thì tràn, ba thẻ thì lọt.

Dữ liệu để phát lại: `videos/07-who-holds-the-book/rebalance.json` và `late-reopen.json`, các sự kiện `MARK`, `ASSIGNED`, `REVOKED`, `LOST`, `START`, `DONE`, `HEARTBEAT`, `GROUP`.

## Cách ghi

Markdown: dòng đầu `# Tiêu đề video`, rồi `Góc mở: …`. Mỗi cảnh `## N · id-ngan · nhãn ngắn trên hình (tối đa 5 từ) · ten_canh_tieng_anh`, một dòng `Hình: …`, sau đó mỗi nhóm câu đọc là một đoạn riêng.
