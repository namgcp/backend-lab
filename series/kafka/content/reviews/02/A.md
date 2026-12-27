1. [sơ đồ câu hỏi] Tiêu đề: Bếp tắt. / Đơn có mất không?
   - Tắt bếp trước, rồi mới đặt một tô phở.
   - Đơn có mất không? Mình chạy thử luôn.
2. [log thật] Tiêu đề: Bếp tắt, / đơn vẫn gửi được.
   - Bếp đang tắt, mà đơn 101 vẫn báo đã gửi.
   - Hơn năm giây sau, mình mở lại bếp.
   - Bếp nhận đúng đơn 101. Đơn không mất.
3. [sơ đồ] Tiêu đề: Đơn nằm chờ / trong Kafka.
   - Lúc bếp tắt, Kafka vẫn chạy.
   - Kafka giữ đơn, chờ bếp quay lại đọc.
4. [code: lệnh docker compose up] Tiêu đề: Bạn cũng / chạy được.
   - Muốn tự thử, bạn cần Docker và một lệnh này.
   - Lệnh này khởi động Kafka ngay trên máy bạn.
5. [code: image và ports trong compose.yaml] Tiêu đề: File cấu hình / nói gì?
   - Trong file cấu hình, dòng này chọn phiên bản Kafka.
   - Dòng này mở cổng 29092 ra máy bạn.
   - Chương trình đặt món và bếp đều kết nối vào cổng đó.
6. [ghi nhớ] Tiêu đề: Gửi. Chờ. Đọc.
   - Bên gửi không cần chờ bếp mở.
   - Kafka lưu đơn lại.
   - Bếp mở lại thì đọc tiếp.
7. [câu hỏi kết] Tiêu đề: Tắt Kafka / thì sao?
   - Tắt bếp thì đơn còn. Vậy tắt chính Kafka thì sao?
   - Tập ba, mình tắt thử từng bên.
