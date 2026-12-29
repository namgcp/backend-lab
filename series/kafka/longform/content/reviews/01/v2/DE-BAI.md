# Chấm độc lập bản v2 — video chia sẻ và hướng dẫn

Người dùng đã bác hình v1: không nhúng source/IDE/file cấu hình vào video; source Spring là bằng chứng/tài liệu đi kèm, nếu nhắc triển khai thì chỉ nói ngắn. Video khoảng 15 phút phải chia sẻ, giải thích và hướng dẫn bằng hình có diễn biến, thao tác và kết quả. Không thay các đoạn code bằng bảng chữ đặc khác.

Chỉ đọc, không sửa repo. Chấm A.json, B.json, C.json trong thư mục này và xem các hình thật tại `series/kafka/longform/videos/01-spring-orders/artifacts/candidates/A/artifacts/preview/` (tương tự B/C). Mỗi bản có storyboard.jpg, 20 khung chính và 3 nhịp hình cho từng cảnh. Phải xem storyboard và một số khung đầy đủ, không chỉ đọc tên layout. Các ảnh là preview, chưa phải video chuyển động/giọng đã được tạo.

Ba góc mở: A bắt đầu bằng consumer tắt mà đơn gửi được; B bắt đầu bằng kết quả bình thường rồi đưa lượt thực hành lên sớm; C bắt đầu từ ý nghĩa chữ thành công. Cả ba là kịch bản đầy đủ, 900 giây dự kiến, không dùng code làm hình. Có thể hiện một lệnh thao tác ngắn mỗi nhịp khi tự thử, khác với đọc source. Người học chưa phải biết code để theo phần giải thích; muốn tự chạy thì chuẩn bị theo README.

Bằng chứng ở `series/kafka/longform/videos/01-spring-orders/evidence.json`; lab Java/Spring ở `series/kafka/longform/labs/01-spring-orders/`. Source/evidence không đổi từ lần chạy thật và đã dọn bằng make down. Khi container Kafka dừng, DH-003 báo ConfigException do không phân giải được hostname: không diễn thành timeout/retry, không suy rộng bảo đảm không mất dữ liệu. Consumer trong lab chỉ in log, không nấu món hoặc hoàn thành nghiệp vụ thật.

Chỉ chấm vai trò được giao: nguoi_moi (hiểu và làm theo), ky_su (độ đúng và hình không nói quá bằng chứng), nguoi_luot (người học video dài, nhịp chia sẻ và khả năng giữ chú ý), bien_tap (lời tự nhiên, mạch và lời khớp hình). Không đọc file kết quả/điểm hoặc ý kiến người khác, kể cả kết quả v1. Trả JSON: perspective, scores {A,B,C} số/10, vote A/B/C, reasons [], must_fix [{candidate,scene_id,issue,suggested_change}], optional []. Góp ý sở thích khác với lỗi bắt buộc sửa. Điểm là nhận định agent, không phải thử với khán giả thật.
