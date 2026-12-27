"""Tự khởi động Kafka mới, chạy thí nghiệm tắt bếp và thử địa chỉ, rồi lưu bằng chứng.

Môi trường kafka-series-ep02 được dựng lại từ đầu, nên đơn đã gửi trong đó sẽ mất.
"""
import json
import platform
import queue
import signal
import subprocess
import sys
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import confluent_kafka
from confluent_kafka.admin import AdminClient, NewTopic

ROOT = Path(__file__).resolve().parent
RUN = uuid.uuid4().hex[:8]
TOPIC = f"ep02-{RUN}"
log, checks, addresses = [], [], []
start = time.monotonic()


def compose(*args, check=True):
    p = subprocess.run(["docker", "compose", *args], cwd=ROOT, capture_output=True, text=True, timeout=180)
    if check and p.returncode:
        raise RuntimeError(p.stderr)
    return p


def note(ben, dong):
    log.append({"giay": round(time.monotonic() - start, 3), "ben": ben, "dong": dong})
    print(f"{log[-1]['giay']:7.3f}s  {ben:<4} {dong}", flush=True)


def check(ok, label):
    if not ok:
        raise AssertionError(label)
    checks.append(label)
    print(f"PASS {label}", flush=True)


class Kitchen:
    def __init__(self):
        self.lines = queue.Queue()
        self.p = subprocess.Popen([sys.executable, str(ROOT / "kitchen.py"), "--topic", TOPIC, "--nhom", f"bep-{RUN}"], stdout=subprocess.PIPE, text=True)
        self.t = threading.Thread(target=self.read, daemon=True)
        self.t.start()
        self.expect("BẾP MỞ CỬA")

    def read(self):
        for line in self.p.stdout:
            note("bếp", line.strip())
            self.lines.put(line.strip())

    def expect(self, prefix):
        line = self.lines.get(timeout=60)
        assert line.startswith(prefix), f"Chờ {prefix!r}, nhận {line!r}"
        return line

    def stop(self):
        self.p.send_signal(signal.SIGINT)
        assert self.p.wait(30) == 0
        self.t.join(5)
        self.expect("BẾP ĐÓNG CỬA")


def order(ma_don, mon, *extra):
    return subprocess.run([sys.executable, str(ROOT / "order.py"), mon, "--topic", TOPIC, "--ma-don", ma_don, *extra], capture_output=True, text=True, timeout=40)


def create_topic():
    admin = AdminClient({"bootstrap.servers": "127.0.0.1:29092"})
    admin.create_topics([NewTopic(TOPIC, 1, 1)])[TOPIC].result(30)


def address(label, p, should_work):
    out = (p.stdout + p.stderr).strip()
    addresses.append({"truong_hop": label, "ket_noi_duoc": p.returncode == 0, "output": out[-600:]})
    check((p.returncode == 0) == should_work, f"{label}: {'kết nối được' if should_work else 'không kết nối được'}")


compose("down")
t = time.monotonic()
compose("up", "-d", "--wait", "kafka")
ready = round(time.monotonic() - t, 1)
print(f"Kafka sẵn sàng sau {ready}s (image đã tải sẵn)")
kitchen = None
try:
    create_topic()
    start = time.monotonic()
    kitchen = Kitchen()
    kitchen.stop()
    p = order("DH-101", "Phở bò")
    note("đặt", p.stdout.strip())
    check(p.returncode == 0 and "ĐÃ GỬI" in p.stdout and kitchen.p.poll() is not None, "bếp đã tắt, đơn vẫn gửi thành công")
    time.sleep(5)
    kitchen = Kitchen()
    got = kitchen.expect("BẾP NHẬN")
    sent, received = log[-3]["giay"], log[-1]["giay"]
    check("DH-101" in got and received - sent > 5, "mở lại bếp, nhận đúng đơn đã gửi hơn 5 giây trước")
    kitchen.stop()

    khach = ("--profile", "thu-them", "run", "--rm", "--no-deps", "-T", "-e", "KAFKA_HEAP_OPTS=-Xmx128m", "khach", "--list", "--bootstrap-server")
    cases = [
        ("chương trình trên máy, dùng 127.0.0.1:29092", True, lambda: order("DH-102", "Bún chả")),
        ("chương trình trên máy, dùng kafka:9092", False, lambda: order("DH-103", "Bún chả", "--dia-chi", "kafka:9092")),
        ("chương trình trong Docker, dùng kafka:9092", True, lambda: compose(*khach, "kafka:9092", check=False)),
        ("chương trình trong Docker, dùng 127.0.0.1:29092", False, lambda: compose(*khach, "127.0.0.1:29092", check=False)),
    ]
    with ThreadPoolExecutor(4) as pool:  # Bốn trường hợp không phụ thuộc nhau.
        results = [pool.submit(run) for _, _, run in cases]
    for (label, should_work, _), result in zip(cases, results):
        address(label, result.result(), should_work)

    compose("-f", "compose.yaml", "-f", "compose.sai-dia-chi.yaml", "up", "-d", "--wait", "kafka")
    # Đổi cấu hình làm Compose tạo lại container nên topic mất; tạo lại từ bên trong để chỉ còn địa chỉ là sai.
    kafka_topics = ("exec", "-T", "kafka", "/opt/kafka/bin/kafka-topics.sh", "--bootstrap-server", "localhost:9092")
    compose(*kafka_topics, "--create", "--if-not-exists", "--topic", TOPIC, "--partitions", "1", "--replication-factor", "1")
    assert TOPIC in compose(*kafka_topics, "--list").stdout.split()
    address("cổng đúng nhưng Kafka báo sai địa chỉ (kafka:29092)", order("DH-104", "Cơm tấm"), False)
finally:
    if kitchen and kitchen.p.poll() is None:
        kitchen.p.kill()
    compose("up", "-d", "--wait", "kafka", check=False)

out = ROOT / "artifacts"
out.mkdir(exist_ok=True)
(out / "evidence.json").write_text(json.dumps({
    "run": RUN, "thoi_diem_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "moi_truong": {"kafka_image": "apache/kafka:4.4.0", "confluent_kafka": confluent_kafka.version(), "librdkafka": confluent_kafka.libversion()[0],
                   "python": platform.python_version(), "topology": "1 broker, 1 partition, 1 bản sao"},
    "giay_khoi_dong_image_da_tai": ready, "checks": checks, "dia_chi": addresses, "log": log}, ensure_ascii=False, indent=2) + "\n")
print(f"{len(checks)} checks passed. Bằng chứng: artifacts/evidence.json")
