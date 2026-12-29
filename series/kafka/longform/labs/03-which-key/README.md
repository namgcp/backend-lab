# Bài 03 — lấy gì làm key?

Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka 4.4.0, một broker. Chỉ cần Docker và Make:

```sh
make keys
```

Mất khoảng ba phút (lần đầu lâu hơn vì tải thư viện). Chín buổi trưa, mỗi buổi một topic mới ba partition, bếp làm mỗi dòng 50 ms. Số dưới đây là lượt 1 / lượt 2.

| Buổi | Key | Kết quả |
| --- | --- | --- |
| `trong-mot-may` | trống, một producer | 39 / 26 đơn (trong 240) hủy trước khi đặt, món vẫn ra |
| `trong-ba-may` | trống, ba producer | 82 / 97 đơn sai thứ tự, 43 / 51 đơn hủy rồi món vẫn ra |
| `ma-don` | mã đơn, ba producer | 0 / 0 |
| `cong-ty-ma-cong-ty` | mã công ty | 100 suất dồn một partition, chờ lâu nhất 2,93 / 2,68 s |
| `cong-ty-ma-don` | mã đơn | chờ lâu nhất 0,27 / 0,24 s, nhưng 29 / 22 suất của công ty bị suất đặt sau vượt |
| `cong-ty-theo-tang` | mã công ty + tầng | chờ lâu nhất 0,55 / 0,45 s, trong từng tầng không suất nào bị vượt |
| `giu-ba-quyen` | mã đơn, quá tải | 0 / 0 đơn sai thứ tự |
| `them-quyen` | như trên, đang chạy thì tăng 3 lên 4 partition | 8 / 9 đơn sai thứ tự; 180 trong 240 key đổi partition |
| `lam-het-roi-them` | ngừng nhận, làm hết, tăng, rồi nhận lại | 0 / 0, ngừng nhận đơn 5,6 / 5,6 s |

Mọi sự kiện ghi vào `artifacts/keys.json`; lượt dùng trong bài nằm ở `videos/03-which-key/keys.json`. `Summary` đếm từ các sự kiện đó.

Điều kiện thí nghiệm:

- Không gán partition bằng tay. Producer dùng partitioner mặc định, `batch.size` 16384, `linger.ms` 5. Key trống thì client giữ một partition tới khi đủ khoảng `batch.size` byte (ở đây 132 dòng) rồi mới chọn lại ngẫu nhiên, nên hai lượt không giống nhau.
- Một đơn ba dòng: "thêm" sau "đặt" 0,4 giây, "hủy" sau "đặt" khoảng 1 giây. Khoảng cách này ngắn hơn thời gian hàng chờ dồn lên; khách thật nhắn cách nhau vài phút mà bếp không ứ thì khó thấy sai.
- Ba buổi cuối đặt `metadata.max.age.ms` 2000 cho cả producer và consumer để không phải đợi; mặc định là 300000 (5 phút).
- Các bếp là consumer trên luồng riêng trong cùng một tiến trình, cùng group, dùng chung một bảng đơn trong bộ nhớ. Các máy chủ ứng dụng là các producer riêng trong tiến trình đó.
- Bảng đơn viết ngây thơ: hủy một đơn chưa thấy thì bỏ qua. Số giây phụ thuộc máy, không phải phép đo hiệu năng.
