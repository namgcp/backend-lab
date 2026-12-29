# Đề bài v5 — bài 01 "Kafka là gì?"

Video tiếng Việt khoảng 13–15 phút, một người kể chuyện (giọng nam, trầm, gần gũi). Người nghe: lập trình viên từng gọi REST API, chưa dùng Kafka. Người ta phải muốn nghe tiếp kể cả khi không nhìn hình.

## Vì sao bản cũ bị bác (lời người dùng)

"nói không tự nhiên cứ dính tới source code thôi", "nhiều chữ quá không hấp dẫn chút nào", "content nó làm dở quá".

Đọc lại bản cũ thấy: gần nửa số câu là rào đón ("đây không phải…", "mình không khẳng định…", "đừng vội kết luận…"); nói về video và lab thay vì nói về Kafka; chỉ gửi đúng một đơn nên không có gì để mất, không có gì để hồi hộp; giải nghĩa thuật ngữ trước khi người nghe cần; nhắc lại một ý bốn, năm lần.

## Yêu cầu lời

- Viết như đang kể cho một đồng nghiệp nghe ở quán cà phê. Câu ngắn dài xen kẽ. Đọc thành tiếng phải trôi.
- Có mạch: một vấn đề khiến người nghe khó chịu, thử cách quen thuộc, vấp, rồi mới tới Kafka. Mỗi cảnh trả lời một câu hỏi và mở ra câu hỏi kế.
- Thuật ngữ chỉ xuất hiện khi người nghe vừa cần nó: producer, consumer, broker, topic, offset, consumer group. Không giảng partition, replica, commit; được hứa sẽ nói ở bài sau, một câu.
- Không nhắc source, repo, lab, lệnh, README, "video này", "cảnh sau", "như trên hình". Tối đa một câu ở cuối nói có thể tự chạy lại. Có thể nói "mình đã chạy thử thật".
- Rào đón tối đa ba câu trong cả bài, đặt đúng chỗ, nói thẳng thành kiến thức (ví dụ "Kafka chỉ giữ dữ liệu trong thời hạn bạn đặt").
- Tránh giọng văn máy: "không chỉ… mà còn", "hãy cùng khám phá", "chìa khóa", dấu gạch ngang nối ý, liệt kê ba thứ cho đủ bộ, câu chốt sáo.
- Tổng 2600–3000 từ (đếm theo dấu cách). Khoảng 14–18 cảnh.

## Số liệu thật, chỉ được dùng đúng như sau

Cùng một giờ trưa giả lập, 60 đơn, 0,2 giây một đơn, khách không bấm lại. Bếp mỗi đơn làm 0,05 giây. Bếp bị tắt sau đơn 15, sau đơn 30 mới có người bật lại; ứng dụng mất khoảng một giây để khởi động. Bếp nghỉ tổng cộng khoảng bốn giây.

| | Gọi thẳng bếp (REST) | Đi qua Kafka |
| --- | --- | --- |
| Đơn khách gửi được | 41/60 | 60/60 |
| Đơn hỏng | 19: từ đơn 16 tới đơn 34 | 0 |
| Bếp làm được | 41 | 60, đúng thứ tự gửi, không đơn nào lặp |
| Khi bếp mở lại | những đơn hỏng không quay lại | 20 đơn đang chờ, bắt đầu làm từ đơn 16; đuổi kịp ở đơn 43, khoảng 1,5 giây sau khi mở |
| Đơn chờ lâu nhất | không có | đơn 16, chờ gần 4 giây |

- Chạy lại lần hai: gọi thẳng hỏng 18 đơn, qua Kafka vẫn 0.
- Sau giờ trưa, bật thêm một ứng dụng thống kê hoàn toàn mới, trước đó chưa từng chạy. Nó đọc đủ 60 đơn từ đơn đầu tiên: phở bò 24, bún chả 18, cơm tấm 12, bánh mì 6. Mất chưa tới một phần mười giây. Bếp không phải sửa gì, không phải gửi lại.
- Tắt chính Kafka rồi gửi một đơn: bên gửi báo lỗi ngay, đơn không vào đâu cả.

Giới hạn phải tôn trọng: bếp được tắt bình thường, không phải bị giết đột ngột (chết giữa chừng thì có thể làm lặp hoặc sót tùy cách cấu hình, bài sau). Một máy chủ Kafka duy nhất. "Gửi được" nghĩa là Kafka đã nhận và lưu, chưa phải món đã nấu. Dữ liệu trong Kafka không bị xóa khi đọc, chỉ bị dọn theo thời hạn đặt trước (mặc định bảy ngày). Ứng dụng mới muốn đọc từ đầu phải chọn đọc từ đầu; mặc định của Kafka là chỉ đọc cái mới.

## Người nghe phải mang về được

1. Vì sao gọi thẳng làm hai ứng dụng sống chết cùng nhau.
2. Kafka là gì, nói được bằng một câu của chính họ.
3. Producer, broker, consumer, topic, offset: mỗi từ gắn với một khoảnh khắc trong chuyện.
4. Đọc xong dữ liệu vẫn còn, nên ứng dụng ra đời sau vẫn đọc được chuyện cũ.
5. Khi nào không nên dùng Kafka, và cái giá phải trả.

## Hình (ghi một dòng mỗi cảnh)

Ít chữ, tối đa 18 từ một khung, không code, không IDE. Có thể dùng 60 ô đơn đổi màu, hàng đơn chờ dài ra rồi ngắn lại, đồng hồ, bếp sáng/tắt, cuốn sổ có số dòng và các dải đánh dấu của từng người đọc.

## Cách ghi

Markdown: dòng đầu `# Tiêu đề video`, rồi `Góc mở: …`. Mỗi cảnh `## N · id-ngan · nhãn ngắn trên hình (tối đa 5 từ)`, một dòng `Hình: …`, sau đó mỗi câu hoặc nhóm câu đọc là một đoạn riêng.
