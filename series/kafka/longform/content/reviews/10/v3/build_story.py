"""FINAL.md + lượt chạy thật -> story.json, evidence.json, pacing.json của bài 10."""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[6] / "tools/longform"))
from script import LONG, obs, write

SLUG = "10-wait-for-the-next"
run = json.loads((LONG / "videos" / SLUG / "trips.json").read_text())
trips, ends = defaultdict(list), defaultdict(list)
for e in run["events"]:
    if e["event"] == "TRIPS":
        trips[e["round"]].append(e)
    elif e["event"] == "LAP_END":
        ends[e["round"]].append(e)


def span(values, unit=""):
    a, b = min(values), max(values)
    return (str(a) if a == b else f"{a} tới {b}") + unit


def sec(values, digits=1):
    return span([round(v / 1000, digits) for v in values], " giây").replace(".", ",")


def count(k):
    return span([len(t["at_ms"]) for t in trips[k]], " chuyến")


def took(k, digits=1):
    return sec([e["took_ms"] for e in ends[k]], digits)


def mean(v):
    return sum(v) / len(v)


def waits(k, pick, digits=2):
    return sec([pick(e["waits_ms"]) for e in ends[k]], digits)


p99 = lambda v: sorted(v)[math.ceil(.99 * len(v)) - 1]
for e in ends["ngay-500"]:
    assert [i + 1 for i, w in enumerate(e["waits_ms"]) if w > 400] == list(range(958, 1011))
assert (count("vang-5"), count("vang-100"), count("nhap-5"), count("nhap-100"), count("nhap-mot-luot"), count("ngay-500")) == \
    ("20 chuyến", "20 chuyến", "200 chuyến", "200 chuyến", "3 chuyến", "24 chuyến")
first = [ends[f"mo-cua-{n}-lan{i}"][0]["waits_ms"][0] for n in (0, 10) for i in (1, 2, 3)]
size = lambda k: span([round(sum(t["bytes"]) / 1e6, 2) for t in trips[k]], " triệu byte").replace(".", ",")
observations = [
    obs("Hai trăm đơn, đợi từng tờ, mặc định", count("nhap-5"), took("nhap-5")),
    obs("Hai trăm đơn, đợi từng tờ, nán một phần mười giây", count("nhap-100"), took("nhap-100")),
    obs("Hai trăm đơn, gửi hết rồi mới đợi, mặc định", count("nhap-mot-luot"), took("nhap-mot-luot", 2)),
    obs("Hai mươi khách khuya, mặc định", count("vang-5"), "trung bình đợi " + waits("vang-5", mean)),
    obs("Hai mươi khách khuya, nán một phần mười giây", count("vang-100"), "trung bình đợi " + waits("vang-100", mean)),
    obs("Khách đầu tiên sau khi mở ứng dụng", "sáu lần mở", "đợi " + sec(first, 2)),
    obs("Một nghìn khách trưa, khỏi nán", count("dong-0"), "trung bình đợi " + waits("dong-0", mean)),
    obs("Một nghìn khách trưa, mặc định", count("dong-5"), "người lâu nhất " + waits("dong-5", max)),
    obs("Một nghìn khách trưa, nán một phần mười giây", count("dong-100"), "trung bình đợi " + waits("dong-100", mean)),
    obs("Một nghìn khách trưa, mỗi đơn một chuyến", count("dong-khong-gom"), "người cuối " + waits("dong-khong-gom", lambda v: v[-1], 1)),
    obs("Trọn một ngày, mặc định", count("ngay-5"), f"trung bình {waits('ngay-5', mean)}, p99 {waits('ngay-5', p99)}"),
    obs("Trọn một ngày, nán nửa giây", count("ngay-500"), f"trung bình {waits('ngay-500', mean)}, p99 {waits('ngay-500', p99)}"),
    obs("Mười khách khuya, nán nửa giây", "đủ cả mười người", "đợi " + sec([w for e in ends["ngay-500"] for w in e["waits_ms"][1000:]], 2)),
    obs("Khách 957 và khách 958, nán nửa giây", "khách 957 đợi " + waits("ngay-500", lambda v: v[956]), "khách 958 đợi " + waits("ngay-500", lambda v: v[957])),
    obs("Hai mươi nghìn đơn cũ, mặc định", f"{count('so-khong-nen')}, {size('so-khong-nen')}", took("so-khong-nen")),
    obs("Hai mươi nghìn đơn cũ, túi to và nén", f"{count('so-ca-hai')}, {size('so-ca-hai')}", took("so-ca-hai", 2)),
    obs("Hai mươi nghìn đơn cũ, chỉ nén", f"{count('so-zstd')}, {size('so-zstd')}", took("so-zstd")),
    obs("Hai mươi nghìn đơn cũ, chỉ túi to", f"{count('so-tui-128')}, {size('so-tui-128')}", took("so-tui-128", 2)),
    obs("Năm mươi lời nhắn ngắn, mỗi lời một chuyến", f"không nén {sum(trips['ngan-khong-nen'][0]['bytes'])} byte", f"nén {sum(trips['ngan-zstd'][0]['bytes'])} byte")]
rounds = {"vang-5", "vang-100", "nhap-5", "nhap-100", "nhap-mot-luot", "dong-0", "dong-5", "dong-100", "dong-khong-gom", "ngay-5", "ngay-500",
          "so-khong-nen", "so-ca-hai", "so-zstd", "so-tui-128", "ngan-khong-nen", "ngan-zstd"} | {k for k in ends if k.startswith("mo-cua-")}
events = [e for e in run["events"] if e.get("round") in rounds and e["event"] in ("LAP_START", "TRIPS", "LAP_END")]
if __name__ == "__main__":
    for o in observations:
        print(o)
    write(HERE, SLUG, "wait_for_next", "C", "Chị quản lý nhập hai trăm đơn, chỉnh cho nhanh lại chậm gấp ba",
          "Hai phiếu C, một A, một B. Mượn trò đếm tới ba và cuốn sổ lật qua trang của B, câu hai đứa nhường nhau của A.", run, events, observations)
