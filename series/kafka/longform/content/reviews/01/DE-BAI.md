# Đề bài chấm độc lập — Kafka bài dài 01

Lộ trình đã duyệt: 24 bài khoảng 15 phút, Java/Spring Boot/Spring Kafka, 16:9. Đây là vòng 1 chấm ba kịch bản đầy đủ A/B/C; chưa tạo giọng hoặc video. Mỗi bản có góc mở và thứ tự riêng, dùng chung phần code và thí nghiệm để không thay đổi phạm vi bằng chứng giữa các bản.

Đọc A.json, B.json, C.json (hoặc bản .md đầy đủ cùng tên), source tại `series/kafka/longform/labs/01-spring-orders/`, và bằng chứng tại `series/kafka/longform/videos/01-spring-orders/evidence.json`. Đường dẫn visual trong candidate tính từ thư mục video tương lai, không phải thư mục reviews. Không đọc ý kiến của góc nhìn khác hoặc file tổng hợp kết quả. Không sửa file trong repo.

Bằng chứng đã chạy thật, 11 quan sát, make down đã xong. Chú ý lần Kafka dừng báo ConfigException vì hostname Kafka không phân giải được trong Docker; đó không phải lần timeout/retry. DH-004 có timestamp nhận sớm hơn dòng SENT 2 ms: listener có thể in trước khi producer in callback/result, không được vẽ thành quan hệ nhân quả bắt buộc từ thứ tự dòng log. Nói kết quả theo điều kiện của lab một broker, không hứa không mất dữ liệu trong mọi lỗi.

Bốn góc nhìn (mỗi người chỉ chấm vai trò được giao):

- `nguoi_moi`: lập trình viên Java biết Spring cơ bản nhưng chưa dùng Kafka; hiểu, nhớ và tự làm lại được gì, chỗ nào thiếu bước.
- `ky_su`: kỹ sư Kafka/Spring, đọc cả source và evidence; câu nào sai, nói quá bằng chứng, cấu hình/mã/khung hình không khớp.
- `nguoi_luot`: người học video dài; sức hút, nhịp học khoảng 15 phút, điểm dễ bỏ dở và khả năng theo thao tác. Không chấm theo nhịp Shorts.
- `bien_tap`: lời tiếng Việt tự nhiên, độ dài, mạch nối, lời khớp hình, chỉ dẫn thao tác rõ.

Trả JSON: perspective, scores {A: số/10, B: số/10, C: số/10}, vote (A/B/C), reasons (mảng ngắn), must_fix (mảng có candidate, scene_id, issue, suggested_change), optional (mảng). Bầu một bản. Nêu rõ lỗi thực sự phải sửa và góp ý tùy chọn; không bịa kết quả hoặc điểm của góc khác. Điểm là nhận định của agent, không phải thử nghiệm với khán giả thật.
