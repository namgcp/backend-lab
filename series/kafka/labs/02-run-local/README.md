# Kafka 02 — Tự chạy Kafka local và đọc cấu hình tối thiểu

Bạn tự chạy Kafka trên máy, rồi thử câu hỏi của tập 01: tắt bếp trước, đặt món sau, đơn có mất không? Cần xem tập 01 trước.

## Chạy

Cần Docker đang chạy, Docker Compose v2+, `make`, [uv](https://docs.astral.sh/uv/) và cổng `29092` còn trống. Nếu đang chạy tập 01, hãy `make down` ở thư mục đó trước. Lần đầu cần mạng để tải Kafka.

```sh
make up
```

1. Cửa sổ thứ nhất: `make kitchen`. Khi thấy `BẾP MỞ CỬA`, nhấn `Ctrl+C` để tắt bếp.
2. Cửa sổ thứ hai: `make order MON="Phở bò"`. Đơn vẫn gửi được dù bếp đang tắt.
3. Quay lại cửa sổ thứ nhất, chạy `make kitchen` lần nữa.

## Kết quả cần thấy

Bếp nhận đúng mã đơn đã gửi lúc nó đang tắt:

```text
ĐÃ GỬI   DH-xxxxxx  Phở bò
BẾP MỞ CỬA
BẾP NHẬN DH-xxxxxx  Phở bò
```

## Đọc cấu hình

Mở `compose.yaml`, tập này chỉ cần ba chỗ:

| Dòng | Ý nghĩa |
| --- | --- |
| `image` | Phiên bản Kafka |
| `ports` | Cổng mở ra máy bạn |
| `KAFKA_ADVERTISED_LISTENERS` | Địa chỉ Kafka đưa lại sau khi kết nối; chương trình gửi đơn tới địa chỉ này |

## Thử thêm: địa chỉ nào dùng ở đâu?

| Chương trình chạy ở | Địa chỉ | Kết quả |
| --- | --- | --- |
| Máy bạn | `127.0.0.1:29092` | Được |
| Máy bạn | `kafka:9092` | Không: máy bạn không biết tên `kafka` |
| Trong Docker | `kafka:9092` | Được |
| Trong Docker | `127.0.0.1:29092` | Không: đó là chính container ấy |

Thử một dòng sai: `.venv/bin/python order.py "Bún chả" --dia-chi kafka:9092`. Lệnh báo `Gửi thất bại` sau khoảng 6 giây.

Trường hợp khó đoán hơn: cổng đúng nhưng Kafka báo sai địa chỉ. Chạy `docker compose -f compose.yaml -f compose.sai-dia-chi.yaml up -d --wait kafka` rồi đặt món; lệnh vẫn thất bại. Lệnh này tạo lại Kafka, nên các đơn đã gửi trước đó sẽ mất. Sửa lại bằng `make up`.

## Kiểm tra tự động

`make demo` dựng lại Kafka của tập này từ đầu, chạy 7 kiểm tra trên trong khoảng 45 giây và ghi `artifacts/evidence.json`. Các đơn bạn đã gửi trước đó sẽ mất.

## Giới hạn

Kafka 4.4.0, confluent-kafka 2.16.2, Python 3.13. Một broker, một partition, một bản sao, không mật khẩu: chỉ để học trên máy. Bếp được tắt bình thường; tắt đột ngột để tập 18. Đơn không được giữ mãi mãi (tập 23), và `make down` xóa container cùng dữ liệu.

## Dừng

```sh
make down
```
