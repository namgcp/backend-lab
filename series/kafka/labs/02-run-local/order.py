"""Bên gửi: đặt một món rồi thoát."""
import argparse
import json
import uuid

from confluent_kafka import Producer

parser = argparse.ArgumentParser()
parser.add_argument("mon")
parser.add_argument("--topic", default="don-hang")
parser.add_argument("--ma-don", default=None)
parser.add_argument("--dia-chi", default="127.0.0.1:29092")
args = parser.parse_args()

don = {"ma_don": args.ma_don or f"DH-{uuid.uuid4().hex[:6]}", "mon": args.mon}


def bao_ket_qua(err, msg):
    if err:
        raise SystemExit(f"Gửi thất bại: {err}")
    print(f"ĐÃ GỬI   {don['ma_don']}  {don['mon']}", flush=True)


producer = Producer({"bootstrap.servers": args.dia_chi, "message.timeout.ms": 6000})
producer.produce(args.topic, value=json.dumps(don, ensure_ascii=False), on_delivery=bao_ket_qua)
producer.flush()
