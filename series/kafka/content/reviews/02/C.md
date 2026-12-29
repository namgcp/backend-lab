1. [sơ đồ lỗi kết nối] Tiêu đề: Kafka đang chạy. / Sao không gửi được?
   - Kafka đã chạy, mà chương trình vẫn không kết nối được.
   - Lỗi hay gặp là dùng sai địa chỉ.
2. [sơ đồ] Tiêu đề: Bạn đứng ở đâu?
   - Kafka chạy trong Docker, như một căn phòng riêng.
   - Chương trình của bạn đứng ngoài phòng đó.
3. [code: địa chỉ Kafka báo cho chương trình] Tiêu đề: Hai cánh cửa.
   - Trong phòng thì dùng địa chỉ kafka, cổng 9092.
   - Ngoài phòng thì dùng máy bạn, cổng 29092.
   - Lẫn hai địa chỉ này là không kết nối được.
4. [code: lệnh docker compose up] Tiêu đề: Một lệnh / để chạy.
   - Đúng địa chỉ rồi, chạy lệnh này để bật Kafka.
5. [log thật] Tiêu đề: Tắt bếp, / đơn vẫn còn.
   - Thử luôn: tắt bếp, đặt món, đơn vẫn gửi được.
   - Mở lại bếp, bếp nhận đúng đơn 101.
   - Đơn đã chờ sẵn trong Kafka.
6. [ghi nhớ] Tiêu đề: Đúng cửa / là vào được.
   - Chương trình trên máy, dùng cổng 29092.
   - Kafka nhận và lưu đơn.
   - Bếp mở lại lúc nào thì đọc lúc đó.
7. [câu hỏi kết] Tiêu đề: Ba bên, / ba việc.
   - Kafka chạy rồi. Vậy mỗi bên làm đúng việc gì?
   - Tập ba, mình tắt từng bên để xem.
