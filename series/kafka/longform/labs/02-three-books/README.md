# Bài 02 — ba bếp, một quyển sổ rồi ba quyển sổ

Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka 4.4.0, một broker. Chỉ cần Docker và Make:

```sh
make party
```

Mất khoảng một phút (lần đầu lâu hơn vì tải thư viện). Ba buổi trưa giống nhau, mỗi buổi 240 đơn, 25 ms một đơn, bếp làm mỗi đơn 50 ms:

| Buổi | Partition | Bếp | Xong sau | Chia việc |
| --- | --- | --- | --- | --- |
| `mot-bep` | 1 | 1 | 12,93 s | 240 |
| `ba-bep-mot-quyen` | 1 | 3 | 12,86 s | 240 / 0 / 0 |
| `ba-bep-ba-quyen` | 3 | 3 | 6,10 s | 59 / 86 / 95 |

Lần chạy đối chiếu: 12,98 / 12,90 / 6,10 giây, chia việc y hệt vì key và số partition không đổi.

Sau đó `Board` đọc lại cả buổi và cố tình lấy offset làm mã đơn: topic một partition hiện đủ 240, topic ba partition chỉ còn 95. `Finder` lấy đúng một dòng bằng topic, partition, offset. Kết quả ghi vào `artifacts/party.json`; lượt dùng trong bài nằm ở `videos/02-three-books/party.json`.

Giới hạn: mỗi buổi là một topic tạo mới, không thử tăng partition của topic đang có dữ liệu. Các bếp được bật và chia partition xong trước khi có đơn. Số giây phụ thuộc máy; chỉ dùng để thấy hai bếp không có việc, không phải phép đo hiệu năng.
