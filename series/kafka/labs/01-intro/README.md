# Kafka 01 — Kafka là gì? Dữ liệu đi từ nơi gửi đến nơi nhận như thế nào?

Đặt một món ăn, bếp nhận được đúng đơn đó. Ở giữa là Kafka thật chạy trên máy bạn. Không cần biết Kafka trước.

## Chạy

Cần Docker đang chạy, Docker Compose v2+, `make`, [uv](https://docs.astral.sh/uv/) và cổng `29092` còn trống. Lần đầu cần mạng để tải image và thư viện.

```sh
make up
```

Mở cửa sổ thứ nhất, đây là bếp:

```sh
make kitchen
```

Mở cửa sổ thứ hai, đặt một món:

```sh
make order MON="Phở bò"
```

## Kết quả cần thấy

Mã đơn sinh ngẫu nhiên, nhưng phải giống nhau ở hai cửa sổ:

```text
ĐÃ GỬI   DH-xxxxxx  Phở bò
BẾP NHẬN DH-xxxxxx  Phở bò
```

## Thử thêm

1. Nhấn `Ctrl+C` ở cửa sổ bếp để đóng bếp. `make` có thể báo lỗi khi bị ngắt, điều đó bình thường.
2. Đặt thêm vài món.
3. Chạy lại `make kitchen`. Bếp nhận các đơn đã chờ.

Trong thí nghiệm này bếp được đóng bình thường, nên vị trí đã đọc được lưu trước khi thoát. Trường hợp bếp chết đột ngột có ở tập 18.

## Kiểm tra tự động

```sh
make demo
```

Lệnh này chạy đúng hai chương trình trên, kiểm tra 5 điều kiện và ghi kết quả vào `artifacts/evidence.json`.

## Đọc source

- `order.py`: gửi một đơn, chờ Kafka xác nhận rồi thoát.
- `kitchen.py`: chờ và in từng đơn nhận được.
- `compose.yaml`: một Kafka broker. Tập 02 giải thích file này.
- `run_demo.py`: phần kiểm tra, chưa cần đọc ở tập này.

## Môi trường và giới hạn

Kafka 4.4.0, confluent-kafka 2.16.2, Python 3.13. Một broker, một partition, một bản sao: đủ để học, không phải cấu hình production. Xóa container có thể mất dữ liệu đã gửi.

## Dừng

```sh
make down
```
