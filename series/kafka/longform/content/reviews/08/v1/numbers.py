"""Đếm lại số liệu bài 08 từ sự kiện trong JSON, độc lập với phần tổng kết của Java, rồi đối chiếu hai bên.

python3 numbers.py [lượt-1.json] [lượt-2.json]
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FILES = sys.argv[1:] or [ROOT / "videos/08-lost-or-twice/crash.json", ROOT / "labs/08-lost-or-twice/artifacts/crash-run2.json"]
KEYS = ("group.protocol", "partition.assignment.strategy", "session.timeout.ms", "heartbeat.interval.ms", "max.poll.interval.ms", "max.poll.records", "enable.auto.commit")


def sec(ms):
    return "không" if ms is None else f"{ms / 1000:.1f}s"


def study(path):
    data = json.loads(Path(path).read_text())
    assert data["passed"]
    events = sorted(data["events"], key=lambda e: e["ms"])
    out = {}
    print(f"\n######## {data['run']} | {data['runtime']} | {data['took_s']} giây | {len(events)} sự kiện")
    for name, java in data["rounds"].items():
        ev = [e for e in events if e["round"] == name]
        of = lambda kind, who=None: [e for e in ev if e["event"] == kind and who in (None, e["who"])]
        mark = {e["what"]: e["ms"] for e in reversed(of("MARK"))}
        assert not of("WATCH_FAILED") and not of("CUSTOMERS_FAILED")
        sent = {e["order"]: e for e in of("SENT")}
        served = {}
        for e in of("SERVED"):
            served.setdefault(e["order"], []).append(e["ms"])
        # Hai nguồn: lời của bếp (SERVED) và thứ nằm trên bàn, một tệp ngoài bếp (TABLE). Phải khớp.
        table = Counter(of("TABLE")[0]["received"])
        assert table == Counter({o: len(t) for o, t in served.items()}), name
        two = sorted(o for o in sent if table[o] == 2)
        none = sorted(o for o in sent if table[o] == 0)
        assert (len(sent), two, none, []) == (java["sent"], java["got_two"], java["got_none"], java["got_more"]), name
        row = {"gửi": len(sent), "hai phần": two, "không có gì": none}
        waits = {o: served[o][0] - e["ms"] for o, e in sent.items() if o in served}

        if "killed_at" in java:
            cut, back = mark["cup-dien"], mark["mo khoa-lai"]
            again = [e["order"] for e in ev if e["who"] == "khoa-lai" and e["event"] in ("START", "SKIP")]
            assert [o for o in again if o <= 16] == java["came_again"]
            assert [e["order"] for e in of("SKIP")] == java["skipped"]
            started = Counter(e["order"] for e in of("START"))
            row["điểm chết"], row["khử lặp"] = java["killed_at"], java["dedupe"] or "không"
            row["lúc chết: đã lưu, số phần trên bàn"] = (java["saved_when_killed"], java["portions_when_killed"])
            assert java["portions_when_killed"] == sum(1 for t in served.values() for ms in t if ms < cut)
            row["tới lại sau khi mở"] = java["came_again"]
            row["bỏ qua nhờ sổ hoặc kệ"] = java["skipped"]
            row["bắt tay nấu đơn 16 mấy lần"] = started[16]
            row["sổ đã bưng có 16"] = 16 in of("TABLE")[0]["notebook"]
            row["mở lại, đợi sổ"] = sec(of("ASSIGNED", "khoa-lai")[0]["ms"] - back)
        else:
            row["đợi lâu nhất theo quyển"] = {b: sec(max(w for o, w in waits.items() if sent[o]["book"] == b)) for b in sorted({e["book"] for e in sent.values()})}
            lag = [(e["ms"], e["books"], e["total"]) for e in of("LAG")]
            row["đơn tồn cao nhất"] = max(x[2] for x in lag)
            # Lag đếm đơn chưa báo, không đếm khách chưa có món: lệch nhau nhiều nhất bao nhiêu?
            gaps = []
            for ms, _, total in lag:
                hungry = sum(1 for o, e in sent.items() if e["ms"] <= ms and (o not in served or served[o][0] > ms))
                gaps.append((total - hungry, total, hungry))
            row["lúc lag nói nhiều hơn số khách thật đang đợi nhất (lệch, lag, khách)"] = max(gaps)
        if "people" in java:
            first, last = min(e["ms"] for e in sent.values()), max(t[-1] for t in served.values())
            assert last - first == java["cleared_ms"]
            row["người, có sổ"] = (java["people"], java["holding"])
            row["dọn xong"] = sec(last - first)
            by = Counter(e["who"] for e in of("SERVED"))
            assert {w: n for w, n in java["served_by"].items() if n} == dict(by)
            row["mỗi người"] = java["served_by"]
            row["đơn theo quyển"] = dict(sorted(Counter(e["book"] for e in sent.values()).items()))
            begin = {}
            for e in of("START"):
                begin.setdefault(e["order"], e["ms"])
            each = [served[o][0] - begin[o] for o in sent]
            assert abs(sum(each) / len(each) - java["one_order_ms"]) <= 1
            row["một đơn từ lúc bắt tay tới lúc bưng (trung bình ms)"] = java["one_order_ms"]
            row["đợi trung bình"] = sec(sum(waits.values()) / len(waits))
        if name == "tat-roi-mo":
            cut, back = mark["cup-dien"], mark["co-so-lai"]
            assert back - cut == java["nobody_held_ms"]
            row["không ai cầm sổ"] = sec(back - cut)
            row["lag lúc có sổ lại"] = [t for ms, _, t in lag if ms <= back][-1]
            clear = next(e["ms"] for o, e in sorted(sent.items()) if e["ms"] > back and waits[o] < 1000)
            assert clear - back == java["cleared_after_ms"]
            row["có sổ rồi, dọn thêm"] = sec(clear - back)
            row["từ cúp điện tới hết dồn"] = sec(clear - cut)
            late = [o for o, e in sent.items() if e["ms"] > back and waits[o] > 5000]
            row["khách tới SAU khi bếp có sổ mà vẫn đợi hơn 5 giây"] = len(late)
            row["khách đầu tiên tới sau khi có sổ đợi"] = sec(waits[min(o for o, e in sent.items() if e["ms"] > back)])
            row["khách tới trong lúc không ai cầm sổ"] = sum(1 for e in sent.values() if cut < e["ms"] <= back)
            row["khách tới trong lúc dọn"] = sum(1 for e in sent.values() if back < e["ms"] <= clear)
            row["đường lag, mỗi 10 giây từ lúc cúp"] = [(s, [t for ms, _, t in lag if ms <= cut + s * 1000][-1]) for s in range(0, int((clear - cut) / 1000) + 10, 10)]
        if name == "khach-don-hon-tay":
            opened, three = mark["mo-cua"], mark["du-ba-nguoi"]
            row["đường lag, mỗi 5 giây từ lúc mở cửa"] = [(s, [t for ms, _, t in lag if ms <= opened + s * 1000][-1]) for s in range(5, int((ev[-1]["ms"] - opened) / 1000), 5)]
            row["gọi thêm người lúc, đủ ba người lúc"] = (sec(mark["mo bep-2"] - opened), sec(three - opened))
            clear = max(next(e["ms"] for o, e in sorted(sent.items()) if e["book"] == b and e["ms"] > three and waits[o] < 1000) for b in range(3))
            assert clear - three == java["cleared_after_ms"]
            row["đủ ba người rồi, dọn thêm"] = sec(clear - three)
        if name in ("tram-voi-ba", "cung-lag"):
            row["lag theo thời gian"] = [(sec(ms - mark["don-toi"]), b) for ms, b, _ in lag]
            assert java["longest_wait_ms"] == [max(w for o, w in waits.items() if sent[o]["book"] == b) for b in (0, 1)]
            row["quyển nào hết khách đợi lúc"] = {b: sec(max(served[o][0] for o in sent if sent[o]["book"] == b) - mark["don-toi"]) for b in (0, 1)}
            for level in (10, 3):
                row[f"lần đầu quyển 0 còn tồn dưới hoặc bằng {level}"] = next((sec(ms - mark["don-toi"]) for ms, b, _ in lag if ms > mark["don-toi"] + 1000 and b[0] <= level), None)
        config = {json.dumps({k: e["values"][k] for k in KEYS}) for e in of("CONFIG")}
        assert len(config) == 1
        row["cấu hình"] = json.loads(next(iter(config)).replace("org.apache.kafka.clients.consumer.", ""))
        row["ack"] = {e["ack_mode"] for e in of("CONTAINER")}
        row["assignor Kafka báo"] = {e["assignor"] for e in of("GROUP") if e["assignor"]}
        row["dòng WARN, ERROR"] = dict(Counter(f"{e['level']} {e['message'].split('] ', 1)[-1][:90]}" for e in of("LOG")))
        print(f"\n-- {name}")
        for k, v in row.items():
            print(f"   {k}: {v}")
        out[name] = row
    return out


kept = [study(f) for f in FILES]
if len(kept) == 2:
    print("\n######## Khác nhau giữa hai lượt")
    for name in kept[0]:
        for key in kept[0][name]:
            if kept[0][name][key] != kept[1][name][key]:
                print(f"  {name} · {key}:\n      1: {kept[0][name][key]}\n      2: {kept[1][name][key]}")
