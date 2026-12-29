"""Bên nhận: bếp chờ đơn. Nhấn Ctrl+C để đóng bếp."""
import argparse
import json

from confluent_kafka import Consumer

parser = argparse.ArgumentParser()
parser.add_argument("--topic", default="don-hang")
parser.add_argument("--nhom", default="bep")
parser.add_argument("--dia-chi", default="127.0.0.1:29092")
args = parser.parse_args()

consumer = Consumer({
    "bootstrap.servers": args.dia_chi,
    "group.id": args.nhom,
    "group.protocol": "classic",
    "auto.offset.reset": "earliest",
})
consumer.subscribe([args.topic], on_assign=lambda c, p: print("BẾP MỞ CỬA", flush=True))

try:
    while True:
        msg = consumer.poll(1)
        if msg is None:
            continue
        if msg.error():
            raise SystemExit(f"Lỗi đọc: {msg.error()}")
        don = json.loads(msg.value())
        print(f"BẾP NHẬN {don['ma_don']}  {don['mon']}", flush=True)
except KeyboardInterrupt:
    print("BẾP ĐÓNG CỬA", flush=True)
finally:
    consumer.close()  # Lưu lại vị trí đã đọc trước khi thoát.
