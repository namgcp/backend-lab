# Đề bài — bài 02 "Bên trong Kafka: record, topic, partition và offset"

Video tiếng Việt khoảng 13–15 phút, một người kể chuyện (giọng nam, trầm, gần gũi). Người nghe: lập trình viên từng gọi REST API, đã xem bài 01. Người ta phải muốn nghe tiếp kể cả khi không nhìn hình.

## Bài 01 đã kể gì (đọc `../../01/v5/FINAL.md`, đó là giọng văn chuẩn, người dùng đã duyệt)

Quán ăn, ứng dụng đặt món gửi đơn vào Kafka, bếp tự tới đọc. Kafka là một cuốn sổ chung chỉ ghi thêm vào cuối; mỗi bên có dải đánh dấu riêng. Đã dùng: producer, broker, consumer, offset (dòng đầu là số không), topic (tên cuốn sổ), consumer group (tên xưng khi tới đọc). Câu cuối bài 01: "Mai mốt là sáu chục nghìn đơn, bạn thuê thêm hai bếp nữa, cùng đọc một cuốn sổ. Làm sao để ba bếp không cùng nấu một tô phở? Bài sau mình kể tiếp." Bài 02 phải trả lời đúng câu đó. Nhắc lại bài 01 thật ngắn, người chưa xem vẫn theo được.

## Người nghe phải mang về được

1. Topic thật ra gồm nhiều quyển nhỏ gọi là partition; mỗi quyển chỉ một bếp trong cùng nhóm đọc, nên không nấu trùng, và số quyển là mức chia việc tối đa.
2. Vì sao thêm bếp mà không thêm quyển thì không nhanh hơn.
3. Mỗi quyển đánh số dòng riêng từ 0. Offset một mình không chỉ ra được dòng nào; phải đủ topic, partition, offset. Đừng dùng offset làm mã đơn.
4. Một dòng (record) có gì: key, value, thời điểm, header; khác với ý nghĩa nghiệp vụ bên trong value.
5. Cái giá: có ba quyển thì không còn một thứ tự chung cho cả buổi, chỉ còn thứ tự trong từng quyển. Mở ra bài 03 (chọn key để các chuyện của cùng một đơn nằm chung một quyển).

## Số liệu thật, chỉ được dùng đúng như sau

Ba buổi trưa giả lập giống nhau, mỗi buổi 240 đơn dồn trong 6 giây (mỗi giây 40 đơn). Một bếp làm mỗi đơn 0,05 giây, tức nhanh nhất 20 đơn một giây. Các bếp cùng nhóm, đã bật sẵn trước giờ trưa.

| Buổi | Quyển | Bếp | Nấu xong hết sau | Chia việc | Người chờ lâu nhất | Hàng chờ dài nhất |
| --- | --- | --- | --- | --- | --- | --- |
| Một | 1 | 1 | 12,9 giây | 240 | đơn 240, chờ 7,1 giây | 132 đơn |
| Hai | 1 | 3 | 12,9 giây | 240 / 0 / 0 (hai bếp ngồi không cả buổi) | đơn 240, chờ 6,9 giây | 130 đơn |
| Ba | 3 | 3 | 6,1 giây | 86 / 59 / 95 (quyển 0 / 1 / 2) | đơn 206, chờ gần 0,3 giây | 7 đơn |

Cả ba buổi: đủ 240 đơn, không đơn nào nấu hai lần. Chạy lại lần hai: 13,0 / 12,9 / 6,1 giây, chia việc y hệt.

- Buổi ba, đơn được chia vào quyển nào là do ứng dụng đặt món (bên gửi) tính từ mã đơn. Quyển 0 có đơn 5, 8, 11, 13, 15…; quyển 1 có đơn 1, 3, 4, 9, 14…; quyển 2 có đơn 2, 6, 7, 10, 12… Chia không đều nhau: 86, 59, 95.
- Buổi ba, đơn 6 nấu xong trước đơn 4, dù gọi sau. Trong từng quyển vẫn đúng thứ tự.
- Màn hình theo dõi của quán lấy số dòng làm mã đơn. Đọc lại sổ của buổi hai: hiện đủ 240 đơn. Đọc lại sổ của buổi ba bằng đúng phần mềm đó: chỉ còn 95 đơn, 145 đơn bị ghi đè. Không có báo lỗi nào. Sửa thành số quyển cùng số dòng: đủ 240. Con số 95 chính là số dòng của quyển dài nhất.
- Dòng số 15 của buổi ba: quyển 0 là đơn 47 (bánh mì, bàn 30), quyển 1 là đơn 50 (cơm tấm, bàn 21), quyển 2 là đơn 46 (phở bò, bàn 23). Màn hình cuối cùng chỉ còn giữ đơn 46.
- Khách đặt qua app thì trả tiền trước, thanh toán ghi vào topic khác, cũng ba quyển. Dòng 15 quyển 0 của sổ thanh toán là đơn 62, không phải đơn 47. Nên phải nói cả tên sổ.
- Tra thẳng bằng sổ đơn, quyển 1, dòng 15 thì lấy đúng một dòng: key là mã đơn 50, value là cơm tấm bàn 21, giờ gửi, và một header ghi đơn đến từ app. Không phải đọc từ đầu.

## Giới hạn phải tôn trọng

- Mỗi buổi dùng một topic tạo mới. KHÔNG nói đã tăng số quyển của một topic đang chạy; nói "buổi thứ ba mở sổ mới, chia sẵn ba quyển".
- "Một quyển chỉ một bếp đọc" là trong cùng một nhóm. Nhóm khác (thống kê) vẫn đọc cả ba quyển.
- Không nấu trùng là nhờ chia quyển trong điều kiện bếp chạy bình thường; bếp chết giữa chừng là chuyện bài khác. Đừng hứa tuyệt đối.
- Số giây chỉ để thấy hai bếp ngồi không, không phải đo hiệu năng Kafka.
- Kafka không hiểu value; với nó là một chuỗi byte. Giờ trên dòng trong bài này là giờ bên gửi đặt, mặc định vậy.
- Offset chỉ tăng trong một quyển; không hứa là liền mạch mãi mãi hay bằng số lượng dòng còn giữ.
- Ba quyển trong bài nằm trên cùng một máy chủ. Có thể nói ngoài đời các quyển được rải ra nhiều máy. Không giảng replica, commit, rebalance, retry.

## Yêu cầu lời

- Viết như đang kể cho một đồng nghiệp nghe ở quán cà phê. Câu ngắn dài xen kẽ. Đọc thành tiếng phải trôi.
- Có mạch: một chuyện khiến người nghe khó chịu hoặc tò mò, thử cách hiển nhiên, vấp, hiểu ra. Mỗi cảnh trả lời một câu hỏi và mở ra câu hỏi kế.
- Thuật ngữ chỉ xuất hiện khi người nghe vừa cần. Trong lời gọi "quyển", rồi mới nói Kafka gọi là partition.
- Không nhắc source, repo, lab, lệnh, README, "video này", "cảnh sau", "như trên hình". Tối đa một câu gần cuối nói có thể tự chạy lại, hướng dẫn ở phần mô tả.
- Rào đón tối đa ba câu cả bài.
- Tránh giọng văn máy: "không chỉ… mà còn", "hãy cùng khám phá", "chìa khóa", dấu gạch ngang nối ý, liệt kê ba thứ cho đủ bộ, câu chốt sáo, câu hỏi tu từ dồn dập.
- Viết số bằng chữ trong lời đọc ("hai trăm bốn mươi đơn"). Tránh câu quá ngắn đứng một mình có chữ dễ đọc nhầm.
- Tổng 2600–3000 từ (đếm theo dấu cách). 14–18 cảnh.

## Hình (ghi một dòng mỗi cảnh)

Ít chữ, tối đa 18 từ một khung, không code. Có sẵn: điện thoại đặt món, bếp sáng/tối, cuốn sổ có số dòng, dải đánh dấu, thẻ đơn, thanh tiến độ, lưới ô, đồng hồ, người. Nên có cảnh phát lại đúng lượt chạy thật.

## Cách ghi

Markdown: dòng đầu `# Tiêu đề video`, rồi `Góc mở: …`. Mỗi cảnh `## N · id-ngan · nhãn ngắn trên hình (tối đa 5 từ)`, một dòng `Hình: …`, sau đó mỗi nhóm câu đọc là một đoạn riêng.
