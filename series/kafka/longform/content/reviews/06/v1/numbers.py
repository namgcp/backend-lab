"""Đếm lại số liệu bài 06 từ sự kiện trong JSON, độc lập với phần tổng kết của Java, rồi đối chiếu hai bên.

python3 numbers.py [lượt-1.json] [lượt-2.json]
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FILES = sys.argv[1:] or [ROOT / "videos/06-where-to-resume/resume.json", ROOT / "labs/06-where-to-resume/artifacts/resume-run2.json"]


def ranges(orders):
    out, orders = [], sorted(orders)
    while orders:
        end = 1
        while end < len(orders) and orders[end] == orders[end - 1] + 1:
            end += 1
        out.append(str(orders[0]) if end == 1 else f"{orders[0]}-{orders[end - 1]}")
        orders = orders[end:]
    return ", ".join(out) or "không"


kept = []
for n, path in enumerate(FILES, 1):
    data = json.loads(Path(path).read_text())
    assert data["passed"]
    events = data["events"]
    print(f"\n######## Lượt {n}: {data['run']} | {data['runtime']} | {data['took_s']} giây")

    def of(name, kind, who=None):
        return [e for e in events if e["round"] == name and e["event"] == kind and who in (None, e["who"])]

    for e in of("chung", "DESCRIBED"):
        print("  ", e["name"], "=", e["value"], e["source"], e["chain"])
    result = {}
    for name, java in data["rounds"].items():
        if name == "client-tran-auto":
            print(f"\n-- {name}: đọc {java['read']}, trước close() lưu {java['committed_before_close']}, sau close() lưu {java['committed_after_close']}")
            assert of(name, "CLOSED")[0]["committed"] == java["committed_after_close"]
            result[name] = java["committed_after_close"]
            continue
        sent = [e["order"] for e in of(name, "SENT")]
        assert sent == list(range(1, java["sent"] + 1)) and all(e["offset"] == e["order"] - 1 for e in of(name, "SENT"))
        done = Counter(e["order"] for e in of(name, "DONE"))
        twice, never = [o for o in sent if done[o] > 1], [o for o in sent if not done[o]]
        assert max(done.values(), default=0) <= 2
        assert [twice, never] == [java["cooked_twice"], java["never_cooked"]]
        started = [e["order"] for e in of(name, "START", "ca-2")]
        assert (started[0] if started else None) == java["second_shift_first_order"]
        closed = of(name, "CLOSED")
        opened = of(name, "OPENED")
        assert closed[0]["committed"] == java["committed_when_closed"] and closed[-1]["committed"] == java["committed_at_end"]
        print(f"\n-- {name} ({opened[0]['setting']}): gửi {len(sent)}")
        for shift in closed:
            who = shift["who"]
            config = of(name, "CONFIG", who)[0]["values"]
            box = of(name, "CONTAINER", who)[0]
            start = next(e for e in opened if e["who"] == who)
            given = of(name, "ASSIGNED", who)
            cooked = [e["order"] for e in of(name, "DONE", who)]
            print(f"   {who}: {box['ack_mode']}, enable.auto.commit={config['enable.auto.commit']}, reset={config['auto.offset.reset']}, session={config['session.timeout.ms']}, "
                  f"mẻ tối đa {config['max.poll.records']}, assignment commit {box['assignment_commit']}, error handler: {box['error_handler']}")
            print(f"       mở cửa thấy đã lưu {start['committed']}; được giao sổ sau {given[0]['ms'] - start['ms'] if given else None} ms; nấu xong {ranges(cooked)}; "
                  f"dừng bằng {shift['signal']} mã {shift['exit']} mất {shift['took_ms']} ms, lúc đó đã lưu {shift['committed']}")
        print(f"   => đọc tiếp từ đơn {java['second_shift_first_order']}; nấu hai lần {len(twice)} [{ranges(twice)}]; không bao giờ nấu {len(never)} [{ranges(never)}]")
        attempts = Counter(e["order"] for e in of(name, "START", "ca-1"))
        if max(attempts.values(), default=0) > 1:
            tries = [e["ms"] for e in of(name, "START", "ca-1") if attempts[e["order"]] > 1]
            print("   số lần thử:", {k: v for k, v in attempts.items() if v > 1}, "trong", tries[-1] - tries[0], "ms")
        for e in of(name, "PURGED") + of(name, "POSITION_GONE") + of(name, "CONSUMER_STOPPED"):
            print("  ", {k: v for k, v in e.items() if k not in ("round",)})
        for e in of(name, "SAID", "ca-2") + of(name, "LOG"):
            print("  ", e["who"], e["level"], e["logger"], "x", e["times"], "|", e["message"][:260], "|", (e["cause"] or "")[:200])
        result[name] = (started[:1], twice, never)
    print("\n-- Hai con số trong lúc nấu: (đơn, vị trí đang đọc, vị trí đã lưu)")
    for name in ("mat-dien-batch", "mat-dien-record", "mat-dien-bao-sau", "mat-dien-bao-truoc", "tram-don-auto"):
        rows = [(e["order"], e["position"], e["committed"]) for e in of(name, "START", "ca-1")]
        print("  ", name, rows if len(rows) <= 20 else [r for i, r in enumerate(rows) if not i or r[2] != rows[i - 1][2] or r is rows[-1]])
    for name in ("giao-viec-batch", "giao-viec-auto"):
        handed, cooking = of(name, "HANDED", "ca-1"), of(name, "START", "ca-1")
        print("  ", name, "giao xong", len(handed), "đơn trong", handed[-1]["ms"] - handed[0]["ms"], "ms;",
              "đã lưu lúc nấu từng đơn:", [(e["order"], e["committed"]) for i, e in enumerate(cooking) if not i or e["committed"] != cooking[i - 1]["committed"]])
    kept.append(result)

if len(kept) == 2:
    print("\n######## Khác nhau giữa hai lượt (đơn đọc tiếp, nấu hai lần, không nấu)")
    for name in kept[0]:
        if kept[0][name] != kept[1][name]:
            print("  ", name, kept[0][name], "|", kept[1][name])
