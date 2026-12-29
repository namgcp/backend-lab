# Vòng sửa lời v4

Phản hồi nguyên văn: “Review lại content trong videos nó nói không tự nhiên cứ dính tới source code thôi”.

Ba bản A/B/C là kịch bản đầy đủ, 18 cảnh, mục tiêu khoảng 15 phút, vùng chấp nhận 12–18 phút. A: câu hỏi bếp nghỉ, ai giữ thông tin; B: theo đường đi một đơn; C: giải nghĩa các mốc thành công. Đã bỏ hai cảnh đọc phần chuẩn bị/dọn môi trường và mọi lời nhắc source/repo/code/quy trình làm video; triển khai Java/Spring chỉ nhắc một câu, thao tác vẫn có khi thật sự làm đổi trạng thái. Hình ít chữ theo motion-v3, không source/IDE, không phụ đề đốt vào hình.

Chỉ đọc, không sửa repo, không đọc ý kiến/điểm của các góc khác. Đọc cả ba JSON đầy đủ và bằng chứng ở longform/videos/01-spring-orders/evidence.json. Lab/source không đổi, đã chạy thật và make down. Consumer chỉ ghi log; DH-003 do producer mới lỗi ConfigException khi không phân giải tên kafka sau khi container bị dừng; không phải phép thử timeout/retry. Dữ liệu giữ nguyên giữa các lượt dừng/bật; tắt consumer ngắn không chứng minh không mất dữ liệu mọi tình huống.

Chấm vai trò được giao. Xem thêm hình nếu có ở artifacts/candidates-v4/A/artifacts/preview/ (B/C tương tự), dưới videos/01-spring-orders. Hình là keyframe, chưa phải video chuyển động; chỉ cần xác minh hình phù hợp với lời/câu hỏi và độ ít chữ. Với giọng điệu, hãy đọc thành tiếng trong đầu: nghe như chia sẻ hay đọc tài liệu/biện hộ? Đừng cho điểm vì có đủ mục trong checklist nếu lời vẫn thiếu tự nhiên.

Trả JSON: perspective, scores {A,B,C} /10, vote A/B/C, reasons [], must_fix [{candidate,scene_id,issue,suggested_change}], optional []. Phân biệt lỗi phải sửa với sở thích. Nêu mâu thuẫn trước/sau khi đổi thứ tự cảnh. Điểm là nhận định agent, không phải số đo khán giả.
