"""Đếm lại số liệu bài 09 từ sự kiện trong JSON, độc lập với phần tổng kết của Java, rồi đối chiếu hai bên.

python3 numbers.py [lượt-1.json] [lượt-2.json]
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FILES = sys.argv[1:] or [ROOT / "videos/09-did-it-arrive/send.json", ROOT / "labs/09-did-it-arrive/artifacts/send-run2.json"]
KEYS = ("acks", "enable.idempotence", "delivery.timeout.ms", "request.timeout.ms", "linger.ms", "max.block.ms", "retries", "buffer.memory", "metadata.recovery.strategy")


def sec(ms):
    return "không" if ms is None else f"{ms / 1000:.2f}s"


def number(code):
    return int(code.split("-")[1])


def study(path):
    data = json.loads(Path(path).read_text())
    assert data["passed"]
    events = data["events"]
    assert all(a["ms"] <= b["ms"] for a, b in zip(events, events[1:]))
    out = {}
    print(f"\n######## {data['run']} | {data['runtime']} | {data['took_s']} giây | {len(events)} sự kiện")
    for name, java in data["rounds"].items():
        ev = [e for e in events if e["round"] == name]
        of = lambda kind: [e for e in ev if e["event"] == kind]
        key = lambda e: (e["code"], e["press"])
        called = {key(e): e["ms"] for e in of("SEND_CALLED")}
        told = {key(e): e for e in of("TOLD")}
        lines = [(e["code"], e["press"]) for e in of("BOOK")]
        # Mỗi lần bấm phải có đúng một kết cục: ném tại chỗ, hoặc send trả về rồi future xong. Và khách được báo đúng một lần.
        threw, back = {key(e): e for e in of("SEND_THREW")}, {key(e): e for e in of("SEND_RETURNED")}
        ok, bad = {key(e): e for e in of("FUTURE_OK")}, {key(e): e for e in of("FUTURE_FAILED")}
        assert set(called) == set(told) == set(threw) | set(back) and not set(threw) & set(back), name
        assert set(back) == set(ok) | set(bad) and not set(ok) & set(bad), name
        for k, t in told.items():
            assert t["accepted"] == (k in ok), (name, k)
            assert abs(t["ms"] - called[k] - t["waited_ms"]) <= 3, (name, k)
        assert [c for c, _ in lines] == java["lines"] and len(told) == java["presses"], name
        assert sum(t["accepted"] for t in told.values()) == java["told_ok"], name
        passed, cut, replied = of("REQUEST_PASSED"), of("REPLY_CUT"), of("REPLY_PASSED")
        assert len(passed) == java["requests_reached_kafka"], name
        # Lúc dây đứt hoặc câm thì không gói đơn nào được lọt qua, kẻo cả buổi vô nghĩa.
        state = "thong"
        for e in ev:
            state = e["state"] if e["event"] == "NET" else state
            assert not (e["event"] == "REQUEST_PASSED" and state in ("dut", "im")), (name, e["ms"])
        copies = Counter(lines)
        row = {
            "bấm": len(told),
            "được báo đã nhận, bị báo lỗi": (len(ok), len(threw) + len(bad)),
            "số dòng trong quyển": len(lines),
            "được báo đã nhận mà KHÔNG có trong quyển": [k[0] for k in told if told[k]["accepted"] and k not in copies],
            "bị báo lỗi mà CÓ trong quyển": {f"{k[0]} lần {k[1]}": copies[k] for k in told if not told[k]["accepted"] and k in copies},
            "bấm một lần mà nhiều dòng": {k[0]: n for k, n in copies.items() if n > 1},
            "ném tại lời gọi": sorted((k[0], round(e["held_ms"], -2), e["cause"].split(".")[-1]) for k, e in threw.items()),
            "lỗi về sau qua future": sorted((k[0], round(e["after_ms"], -2), e["cause"].split(".")[-1]) for k, e in bad.items()),
            "lời gọi send bị giữ hơn 0,1 giây": {f"{k[0]}/{k[1]}": sec(e["held_ms"]) for k, e in sorted({**threw, **back}.items(), key=lambda x: called[x[0]]) if e["held_ms"] > 100},
            "đợi lâu nhất": sec(max(t["waited_ms"] for t in told.values())),
            "đợi lâu nhất mà được nhận": sec(max((t["waited_ms"] for t in told.values() if t["accepted"]), default=None)),
            "gói tới Kafka, lời đáp bị chặn, lời đáp về tới": (len(passed), len(cut), len(replied)),
            "gói biến mất": [c for e in of("REQUEST_LOST") for c in e["codes"]],
            "client tự gửi lại (metric)": of("METRICS")[0]["values"].get("record-retry-total"),
            "thứ tự trong quyển": [number(c) for c, _ in lines],
        }
        assert sorted({k[0] for k in told if not told[k]["accepted"] and k in copies}) == sorted({c for e in cut for c in e["codes"] if c in {k[0] for k in bad}}), name
        if of("SERVED"):
            row["tô ra bàn, đơn bỏ qua"] = (len(of("SERVED")), len(of("SKIP")))
            assert java["served"] == len(of("SERVED"))
        if of("BOOK_COUNT") and len(of("BOOK_COUNT")) > 1:
            row["lúc khách bị báo lỗi, quyển có"] = of("BOOK_COUNT")[0]["lines"]
            assert of("BOOK_COUNT")[0]["lines"] == java["book_when_told"]
        if of("MENU_GOT"):
            row["khách xem thực đơn đợi"] = {e["who"]: sec(e["waited_ms"]) for e in of("MENU_GOT")}
        net = of("NET")
        if len(net) > 1:
            row["sự cố kéo dài"] = sec(net[1]["ms"] - net[0]["ms"])
            back_at = next(e["ms"] for e in net if e["state"] == "thong")
            after = [e["ms"] for e in passed if e["ms"] >= back_at]
            if after:
                row["mạng về rồi, bao lâu thì có gói tới Kafka"] = sec(after[0] - back_at)
        if cut and len(called) < 3:
            row["các lần gửi tới Kafka, tính từ lúc bấm lần đầu"] = [sec(e["ms"] - min(called.values())) for e in passed]
        if name.startswith("sot-ruot"):
            row["bấm lúc nào, tính từ lúc đứt mạng"] = [sec(ms - net[0]["ms"]) for ms in sorted(called.values())]
        if name.startswith("rot-dai"):
            row["từng khách"] = [(k[0], "nhận" if t["accepted"] else "LỖI", sec(t["waited_ms"])) for k, t in sorted(told.items(), key=lambda x: called[x[0]])]
        (config,) = of("CONFIG")
        row["cấu hình"] = {k: config["values"][k] for k in KEYS}
        row["lời nhắc về idempotence"] = [(e["level"], e["message"]) for e in of("LOG") if "Idempotence" in e["message"]]
        messages = {re.sub(r"for \S+-0:\d+ ms", "for <quyển>:<hạn> ms", e["message"]) for e in bad.values()}
        row["câu lỗi"] = sorted(messages)
        print(f"\n-- {name} ({java['settings']})")
        for k, v in row.items():
            if v not in ([], {}, None):
                print(f"   {k}: {v}")
        out[name] = row
    # Hai thế giới ngược nhau, một câu lỗi.
    assert out["chua-toi"]["câu lỗi"] == out["toi-roi-mat-dap"]["câu lỗi"] and len(out["chua-toi"]["câu lỗi"]) == 1
    print("\nĐơn chưa tới và đơn tới rồi mất lời đáp: cùng một câu lỗi, từng chữ:", out["chua-toi"]["câu lỗi"][0])
    return out


kept = [study(f) for f in FILES]
if len(kept) == 2:
    print("\n######## Khác nhau giữa hai lượt")
    for name in kept[0]:
        for key in kept[0][name]:
            if kept[0][name][key] != kept[1][name][key]:
                print(f"  {name} · {key}:\n      1: {kept[0][name][key]}\n      2: {kept[1][name][key]}")
