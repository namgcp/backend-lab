1. [sơ đồ hai chương trình] Tiêu đề: Tự chạy Kafka / trên máy bạn
   - Hôm nay bạn tự chạy Kafka trên máy mình.
   - Chỉ cần Docker, một file cấu hình và ba lệnh.
2. [code: image và ports trong compose.yaml] Tiêu đề: Bước 1. / Đọc file cấu hình.
   - Dòng đầu chọn phiên bản Kafka, ở đây là 4.4.
   - Dòng sau mở cổng 29092 ra máy bạn.
3. [code: địa chỉ Kafka báo cho chương trình] Tiêu đề: Hai địa chỉ, / hai nơi dùng.
   - Kafka báo hai địa chỉ cho các chương trình.
   - Địa chỉ này cho chương trình chạy trong Docker.
   - Địa chỉ này cho chương trình chạy trên máy bạn.
4. [code: lệnh docker compose up] Tiêu đề: Bước 2. / Khởi động.
   - Chạy lệnh này rồi chờ Kafka sẵn sàng.
5. [sơ đồ] Tiêu đề: Bước 3. / Mở hai cửa sổ.
   - Một cửa sổ chạy bếp, một cửa sổ đặt món.
   - Cả hai cùng kết nối tới Kafka.
6. [log thật] Tiêu đề: Tắt bếp, / rồi đặt món.
   - Giờ thử câu hỏi tập trước: bếp tắt, đơn vẫn gửi được.
   - Mở lại bếp, bếp nhận đúng đơn đó.
   - Trong lần thử này, đơn không mất.
7. [ghi nhớ] Tiêu đề: File. Lệnh. Thử.
   - Một file cấu hình.
   - Một lệnh khởi động.
   - Hai chương trình để thử.
8. [câu hỏi kết] Tiêu đề: Ai làm / việc gì?
   - Vậy trong ba bên, mỗi bên làm việc gì?
   - Tập ba mình tách ra xem.
