# Tiêu đề

Một message Kafka, khách bị trừ tiền hai lần — chạy POC để thấy lỗi

# Mô tả video

Consumer đã trừ tiền và commit PostgreSQL, nhưng chết trước khi commit offset Kafka. Khi khởi động lại, cùng record được đọc lại và code cũ trừ tiền lần nữa.

POC đi kèm dùng Kafka + PostgreSQL thật, có crash/restart và đối chứng trước/sau. Bản sửa ghi khóa chống lặp theo payment_id và debit trong cùng transaction DB.

Source code: [THÊM LINK REPO CÔNG KHAI SAU KHI BẠN ĐĂNG SOURCE]

Ví trong video là ví thử nghiệm, không gọi ngân hàng. Nếu gọi cổng thanh toán ngoài, cần cơ chế idempotency theo API của bên đó.

#Kafka #Backend #DistributedSystems #PostgreSQL #LapTrinh

# Bình luận ghim

Chạy `make demo` trong thư mục POC. Kiểm tra topic/partition/offset và số dư trong `artifacts/evidence.json`. Video này có 14 kiểm tra đạt, gồm cả rollback và 8 yêu cầu DB đồng thời. Link source sẽ được thêm khi repo công khai sẵn sàng.
