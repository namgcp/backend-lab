"""Chạy order.py và kitchen.py như người xem, kiểm tra và lưu bằng chứng."""
import json
import platform
import queue
import signal
import subprocess
import sys
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import confluent_kafka
from confluent_kafka.admin import AdminClient, NewTopic

ROOT = Path(__file__).resolve().parent
RUN = uuid.uuid4().hex[:8]
TOPIC = f"ep01-{RUN}"
START = time.monotonic()
log, checks = [], []


def note(ben, pid, dong):
    log.append({"giay": round(time.monotonic() - START, 3), "ben": ben, "pid": pid, "dong": dong})
    print(f"{log[-1]['giay']:7.3f}s  {ben:<4} {dong}", flush=True)


def check(ok, label):
    if not ok:
        raise AssertionError(label)
    checks.append(label)
    print(f"PASS {label}", flush=True)


class Kitchen:
    def __init__(self):
        self.lines = queue.Queue()
        self.p = subprocess.Popen(
            [sys.executable, str(ROOT / "kitchen.py"), "--topic", TOPIC, "--nhom", f"bep-{RUN}"],
            stdout=subprocess.PIPE, text=True)
        self.t = threading.Thread(target=self.read, daemon=True)
        self.t.start()
        self.expect("BẾP MỞ CỬA")

    def read(self):
        for line in self.p.stdout:
            note("bếp", self.p.pid, line.strip())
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


def order(ma_don, mon):
    p = subprocess.Popen([sys.executable, str(ROOT / "order.py"), mon, "--topic", TOPIC, "--ma-don", ma_don],
                         stdout=subprocess.PIPE, text=True)
    out, _ = p.communicate(timeout=30)
    assert p.returncode == 0, out
    note("đặt", p.pid, out.strip())
    return p.pid, out


admin = AdminClient({"bootstrap.servers": "127.0.0.1:29092"})
admin.create_topics([NewTopic(TOPIC, 1, 1)])[TOPIC].result(30)
kitchen = None
try:
    kitchen = Kitchen()
    pid, sent = order("DH-001", "Phở bò")
    got = kitchen.expect("BẾP NHẬN")
    check("DH-001" in sent and "DH-001" in got, "cùng mã đơn hiện ở bên gửi và bên nhận")
    check(pid != kitchen.p.pid, "bên gửi và bên nhận là hai tiến trình riêng")

    kitchen.stop()
    seen = len(log)
    for ma, mon in (("DH-002", "Bún chả"), ("DH-003", "Cơm tấm"), ("DH-004", "Bánh mì")):
        order(ma, mon)
    check(kitchen.p.poll() is not None and all(e["ben"] == "đặt" for e in log[seen:]),
          "bếp đã tắt, ba đơn vẫn gửi thành công")

    kitchen = Kitchen()
    got = [kitchen.expect("BẾP NHẬN").split()[2] for _ in range(3)]
    check(got == ["DH-002", "DH-003", "DH-004"], "mở lại bếp, nhận đủ ba đơn đã chờ")
    time.sleep(3)
    check(kitchen.lines.empty(), "không có đơn nào khác được nhận trong 3 giây tiếp theo")
    kitchen.stop()
finally:
    if kitchen and kitchen.p.poll() is None:
        kitchen.p.kill()

out = ROOT / "artifacts"
out.mkdir(exist_ok=True)
(out / "evidence.json").write_text(json.dumps({
    "run": RUN, "thoi_diem_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "moi_truong": {"kafka_image": "apache/kafka:4.4.0", "confluent_kafka": confluent_kafka.version(),
                   "librdkafka": confluent_kafka.libversion()[0], "python": platform.python_version(),
                   "topology": "1 broker, 1 partition, 1 bản sao"},
    "checks": checks, "log": log}, ensure_ascii=False, indent=2) + "\n")
print(f"{len(checks)} checks passed. Bằng chứng: artifacts/evidence.json")
