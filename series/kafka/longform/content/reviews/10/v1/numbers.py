"""Đếm lại số liệu bài 10 từ sự kiện trong JSON, độc lập với phần tổng kết của Java, rồi đối chiếu hai bên.

python3 numbers.py [lượt-1.json] [lượt-2.json]
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FILES = sys.argv[1:] or [ROOT / "videos/10-wait-for-the-next/trips.json", ROOT / "labs/10-wait-for-the-next/artifacts/trips-run2.json"]
RUSH = 1000


def rank(values, p):
    """Hạng gần nhất, như Java."""
    return sorted(values)[math.ceil(p / 100 * len(values)) - 1]


def mean(values):
    return sum(values) / len(values)


def span(values, digits=0):
    low, high = min(values), max(values)
    show = lambda v: f"{v:.{digits}f}"
    return show(low) if show(low) == show(high) else f"{show(low)}–{show(high)}"


def study(path):
    data = json.loads(Path(path).read_text())
    assert data["passed"]
    events = data["events"]
    assert all(a["ms"] <= b["ms"] for a, b in zip(events, events[1:]))
    java = {(lap["round"], lap["lap"]): lap for lap in data["laps"]}
    config = {e["round"]: e["values"] for e in events if e["event"] == "CONFIG"}
    opened = {e["round"]: e for e in events if e["event"] == "OPEN"}
    started = {(e["round"], e["lap"]): e for e in events if e["event"] == "LAP_START"}
    ended = {(e["round"], e["lap"]): e for e in events if e["event"] == "LAP_END"}
    trips = {(e["round"], e["lap"]): e for e in events if e["event"] == "TRIPS"}
    assert set(java) == set(started) == set(ended) == set(trips)
    laps = defaultdict(list)
    for key, trip in trips.items():
        orders, waits = started[key]["orders"], ended[key]["waits_ms"]
        columns = [trip[c] for c in ("at_ms", "bags", "orders", "bytes")]
        assert len({len(c) for c in columns}) == 1 and columns[0] == sorted(columns[0]), key
        # Ba nơi độc lập phải khớp: đơn đã gửi, đơn proxy đếm trong các chuyến, dòng Kafka đang giữ.
        assert orders == sum(trip["orders"]) == ended[key]["lines_in_book"], key
        row = {"trips": len(trip["at_ms"]), "bags": sum(trip["bags"]), "bytes": sum(trip["bytes"]), "took": ended[key]["took_ms"], "cpu": ended[key]["producer_cpu_ms"], "waits": waits, "orders": orders, "fullest": max(trip["orders"])}
        assert [row["trips"], row["bags"], row["bytes"]] == [java[key][k] for k in ("trips", "bags", "bytes")], key
        if waits:
            assert len(waits) == orders, key
            for p, name in ((50, "p50_ms"), (99, "p99_ms"), (100, "max_ms")):
                assert rank(waits, p) == java[key][name], (key, name)
            assert abs(mean(waits) - java[key]["mean_ms"]) < 0.11, key
        laps[key[0]].append(row)
    print(f"\n######## {data['run']} | {data['runtime']} | {data['took_s']} giây | {len(events)} sự kiện")
    print("mặc định, đọc từ log của buổi vang-5:", config["vang-5"])
    for name in laps:  # mỗi buổi chỉ khác mặc định đúng những dòng đã ghi trong settings/
        changed = {k: v for k, v in config[name].items() if v != config["vang-5"][k]}
        print(f"  {name:22} đường {opened[name]['road']}, {opened[name]['books']} quyển, khác mặc định: {changed or 'không'}")
    print("\nms = mili giây; a–b = thấp nhất và cao nhất giữa các lượt đo trong lần chạy này")
    print(f"{'buổi':22}{'lượt đo':>8}{'đơn':>7}{'chuyến':>11}{'túi':>10}{'đơn/chuyến':>12}{'KB trên đường':>18}{'xong sau ms':>14}{'CPU ms':>10}{'đợi TB':>13}{'p50':>12}{'p99':>12}{'lâu nhất':>13}")
    for name, rows in laps.items():
        get = lambda k: [r[k] for r in rows]
        line = f"{name:22}{len(rows):>8}{rows[0]['orders']:>7}{span(get('trips')):>11}{span(get('bags')):>10}{span([r['orders'] / r['trips'] for r in rows], 1):>12}{span([b / 1000 for b in get('bytes')], 1):>18}{span(get('took')):>14}{span(get('cpu')):>10}"
        if rows[0]["waits"]:
            line += "".join(f"{span([f(r['waits']) for r in rows]):>{w}}" for f, w in ((mean, 13), (lambda v: rank(v, 50), 12), (lambda v: rank(v, 99), 12), (max, 13)))
        print(line)

    print("\nTrọn một ngày: tách khách trưa và khách khuya")
    for name in ("ngay-5", "ngay-500"):
        for r in laps[name]:
            noon, night = r["waits"][:RUSH], r["waits"][RUSH:]
            print(f"  {name:9} cả ngày {mean(r['waits']):.0f} | trưa {mean(noon):.0f} | khuya {mean(night):.0f} (từng khách {min(night):.0f}–{max(night):.0f}) | khách trưa đợi quá 400 ms: {sum(w > 400 for w in noon)} người, là {('khách ' + str(1 + min(i for i, w in enumerate(noon) if w > 400)) + ' tới ' + str(1 + max(i for i, w in enumerate(noon) if w > 400))) if max(noon) > 400 else 'không ai'}")
    print("\nKhách thứ mấy đợi bao lâu khi tắt gom (ms):", [[round(r["waits"][i]) for i in (0, 99, 499, 999)] for r in laps["dong-khong-gom"]])
    print("\nĐo lúc mới mở và đo lại (trung bình 10 khách, ms; trong ngoặc là khách đầu)")
    wrong = []
    for n in (1, 2, 3):
        cold0, warm0 = laps[f"mo-cua-0-lan{n}"]
        cold10, warm10 = laps[f"mo-cua-10-lan{n}"]
        text = lambda r: f"{mean(r['waits']):.0f} ({r['waits'][0]:.0f})"
        wrong.append((mean(warm10["waits"]) < mean(cold0["waits"]), mean(warm0["waits"]) < mean(cold10["waits"]), mean(warm0["waits"]) < mean(warm10["waits"]), mean(cold0["waits"]) < mean(cold10["waits"])))
        print(f"  lần {n}: đợi 0 mới mở {text(cold0)}, chạy lại {text(warm0)} | đợi 10 mới mở {text(cold10)}, chạy lại {text(warm10)}")
    print("  đo 0 trước rồi 10 sau: 10 thắng", sum(w[0] for w in wrong), "/ 3; đo 10 trước rồi 0 sau: 0 thắng", sum(w[1] for w in wrong), "/ 3; cả hai đã chạy nóng: 0 thắng", sum(w[2] for w in wrong), "/ 3; cả hai mới mở: 0 thắng", sum(w[3] for w in wrong), "/ 3")
    print("\nByte so với không nén")
    for kind in ("so", "le", "ngan", "anh"):
        base = laps[f"{kind}-khong-nen"][0]["bytes"]
        print(f"  {kind:5}", {k: f"{100 * laps[f'{kind}-{k}'][0]['bytes'] / base - 100:+.1f}%" for k in ("gzip", "lz4", "zstd", "tui-128", "ca-hai") if f"{kind}-{k}" in laps})
    warnings = [e for e in events if e["event"] == "LOG"]
    print("\ndòng WARN trở lên:", len(warnings), sorted({(e["message"][:150]) for e in warnings}))


if __name__ == "__main__":
    for file in FILES:
        study(file)
