"""Đếm lại số liệu bài 07 từ sự kiện trong JSON, độc lập với phần tổng kết của Java, rồi đối chiếu hai bên.

python3 numbers.py [lượt-1.json] [lượt-2.json]
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FILES = sys.argv[1:] or [ROOT / "videos/07-who-holds-the-book/rebalance.json", ROOT / "labs/07-who-holds-the-book/artifacts/rebalance-run2.json"]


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
        done = Counter(e["order"] for e in of("DONE"))
        sent = {e["order"]: e for e in of("SENT")}
        assert not of("WATCH_FAILED") and not of("CUSTOMERS_FAILED")
        assert len(sent) == java["sent"] and set(done) <= set(sent)
        never = [o for o in sorted(sent) if not done[o]]
        assert never == java["never_cooked"] and {str(o): n for o, n in sorted(done.items()) if n > 1} == java["cooked_more_than_once"]
        row = {"gửi": len(sent), "nấu hơn một lần": {o: n for o, n in sorted(done.items()) if n > 1}, "chưa nấu": len(never)}

        def idle(book, since, until=float("inf")):
            """Khoảng dài nhất giữa hai lần bắt đầu nấu của một quyển, chạm vào đoạn [since, until]."""
            starts = [e for e in of("START") if e["book"] == book]
            pairs = [(b["ms"] - a["ms"], a["who"], b["who"]) for a, b in zip(starts, starts[1:]) if b["ms"] >= since and a["ms"] <= until]
            return max(pairs, key=lambda p: p[0])

        def given(who, book, since):
            return next((e["ms"] - since for e in of("ASSIGNED", who) if e["ms"] >= since and book in e["books"]), None)

        def book_of(who, before):
            held = set()
            for e in ev:
                if e["who"] == who and e["ms"] < before:
                    held = held | set(e["books"]) if e["event"] == "ASSIGNED" else held - set(e["books"]) if e["event"] in ("REVOKED", "LOST") else held
            return sorted(held)

        def close_to(mine, theirs, what):
            assert mine == theirs, (name, what, mine, theirs)

        trouble = next((mark[m] for m in ("cup-dien", "tat-dang-hoang", "dung-hinh", "don-lau", "nhan-me") if m in mark), None)
        if name == "mo-lai-mot-minh":
            row["đợi từ lúc mở lại"] = sec(given("2-khoa-lai", 0, mark["mo 2-khoa-lai"]))
            close_to(given("2-khoa-lai", 0, mark["mo 2-khoa-lai"]), java["waited_since_open_ms"], "đợi")
            row["vào nhóm sau khi mở"] = sec(next(e["ms"] for e in of("SAID", "2-khoa-lai") if "(Re-)joining" in e["message"]) - mark["mo 2-khoa-lai"])
        elif "cup-dien" in mark or "tat-dang-hoang" in mark:
            mine = book_of("2-khoa", trouble)[0]
            a, b = idle(mine, trouble), idle(1 - mine, trouble)
            row["quyển Khoa nằm không"], row["quyển anh Sơn nằm không"] = (sec(a[0]), a[1], a[2]), (sec(b[0]), b[1], b[2])
            row["Sơn được giao quyển Khoa sau"] = sec(given("1-son", mine, trouble))
            close_to(a[0], java["khoa_book_idle"]["ms"], "quyển Khoa"), close_to(b[0], java["son_book_idle"]["ms"], "quyển Sơn")
            close_to(given("1-son", mine, trouble), java["son_got_khoa_book_after_ms"], "giao cho Sơn")
            back = next((e["ms"] for e in of("REVOKED", "1-son") if e["ms"] > trouble), None)
            again = next((e["ms"] for e in of("ASSIGNED", "1-son") if back and e["ms"] >= back), None)
            row["Sơn bị đòi sổ sau, tay không trong"] = (sec(back - trouble), sec(again - back)) if back and again else "không bị đòi"
            waiting = [o for o, e in sent.items() if e["book"] == mine and trouble <= e["ms"] and min((s["ms"] for s in of("START") if s["order"] == o)) - e["ms"] > 5000]
            row["đơn quyển Khoa phải chờ hơn 5 giây"] = len(waiting)
            waiting = [o for o, e in sent.items() if e["book"] != mine and trouble <= e["ms"] and min((s["ms"] for s in of("START") if s["order"] == o)) - e["ms"] > 5000]
            row["đơn quyển Sơn phải chờ hơn 5 giây"] = len(waiting)
            if "mo 2-khoa-lai" in mark:
                row["Khoa mở lại, đợi"] = sec(given("2-khoa-lai", mine, mark["mo 2-khoa-lai"]))
        elif "dung-hinh" in mark:
            order = java["frozen_order"]
            row["đơn dở nấu"] = done[order]
            row["Sơn nhận sổ sau"] = sec(given("1-son", sent[order]["book"], trouble))
            close_to(done[order], java["frozen_order_cooked"], "đơn dở")
            row["Khoa đứng hình"] = sec(mark["tinh-lai"] - mark["dung-hinh"])
        elif trouble:
            order = java["focus_order"]
            batch = {int(o): done[int(o)] for o in java["batch_cooked_times"]}
            assert batch == {int(o): n for o, n in java["batch_cooked_times"].items()}
            row["cả mẻ, số lần nấu"] = batch
            row["đơn để ý, bắt đầu"] = [(sec(e["ms"] - trouble), e["who"]) for e in of("START") if e["order"] == order]
            row["đơn để ý, xong"] = [(sec(e["ms"] - trouble), e["who"]) for e in of("DONE") if e["order"] == order]
            expired = [(sec(e["ms"] - trouble), e["who"]) for e in of("SAID") if "poll timeout has expired. This" in e["message"]]
            assert len(expired) * 2 == java["left_by_poll_timeout"], (name, expired, java["left_by_poll_timeout"])  # Mỗi lần client nói hai câu.
            row["tự rời nhóm"] = expired
            first = next((e["ms"] for e in of("SAID", "2-khoa") if "poll timeout has expired" in e["message"]), None)
            if first:
                beats = [e["ms"] - trouble for e in of("HEARTBEAT", "2-khoa") if trouble < e["ms"] < first]
                row["nhịp heartbeat của Khoa trước khi rời"] = [sec(b) for b in beats]
                close_to(len(beats), java["khoa_heartbeats_before_leaving"], "heartbeat")
            row["commit bị từ chối"] = sum("Failing OffsetCommit" in e["message"] or "Offset commit failed" in e["message"] for e in of("SAID"))
            row["dải lúc ngưng nhìn"] = java.get("committed_when_stopped_watching")
            row["lúc ngưng nhìn, đơn đã gửi mà chưa ai nấu"] = len(never)
        elif name.startswith("them-nguoi"):
            opened = mark["mo 3-moi"]
            slow = next(o for o, e in sent.items() if e["cook_ms"] == 15000)
            slow_done = next(e["ms"] for e in of("DONE") if e["order"] == slow)
            row["trước"], row["thêm người"], row["bớt người"] = java["before"], java["after_join"], java["after_leave"]
            row["đơn 15 giây xong sau khi mở người mới"] = sec(slow_done - opened)
            row["người mới đợi"] = sec(java["newcomer_waited_ms"])
            row["quyển của anh Sơn nằm không"] = [(b, sec(idle(b, opened, mark["on-dinh"])[0])) for b in book_of("1-son", opened)]
            close_to([idle(b, opened, mark["on-dinh"])[0] for b in book_of("1-son", opened)], [g["ms"] for g in java["idle_when_joining"]], "nằm không")
            row["đòi, giao"] = [(sec(e["ms"] - opened), e["who"], e["event"], e["books"]) for e in ev if e["event"] in ("REVOKED", "ASSIGNED") and opened < e["ms"] < mark["on-dinh"]]
            row["lúc bớt người, nằm không"] = [(g["book"], sec(g["ms"])) for g in java["idle_when_leaving"]]
        elif name == "them-tay":
            for hands in (1, 3, 4):
                who, now, most = f"tay-{hands}", 0, 0
                for e in ev:
                    if e["who"] == who and e["event"] in ("START", "DONE"):
                        now += 1 if e["event"] == "START" else -1
                        most = max(most, now)
                assert most == java[f"concurrency_{hands}"]["most_orders_at_once"]
                row[f"concurrency {hands}"] = java[f"concurrency_{hands}"]
        config = Counter(json.dumps({k: v for k, v in e["values"].items() if k in ("group.protocol", "partition.assignment.strategy", "session.timeout.ms", "heartbeat.interval.ms", "max.poll.interval.ms", "max.poll.records", "enable.auto.commit")}) for e in of("CONFIG"))
        assert len(config) == 1
        row["cấu hình"] = json.loads(next(iter(config)).replace("org.apache.kafka.clients.consumer.", ""))
        row["ack"] = {e["ack_mode"] for e in of("CONTAINER")}
        row["assignor Kafka báo"] = {e["assignor"] for e in of("GROUP") if e["assignor"]}
        row["dòng WARN, ERROR"] = dict(Counter(f"{e['level']} {e['message'].split('] ', 1)[-1][:70]}" for e in of("SAID") + of("LOG") if e["level"] in ("WARN", "ERROR")))
        print(f"\n-- {name}")
        for k, v in row.items():
            print(f"   {k}: {v}")
        out[name] = row
    ghost = [(e["ms"], e["state"], [m["member"] + str(m["books"]) for m in e["members"]]) for e in events if e["round"] == "mo-lai-mot-minh" and e["event"] == "GROUP"]
    zero = next(e["ms"] for e in events if e["round"] == "mo-lai-mot-minh" and e["event"] == "MARK" and e["what"] == "cup-dien")
    print("\n-- mo-lai-mot-minh: danh sách nhóm Kafka trả lời, tính từ lúc cúp điện")
    for ms, state, members in ghost:
        print("  ", sec(ms - zero), state, members)
    return out


kept = [study(f) for f in FILES]
if len(kept) == 2:
    print("\n######## Khác nhau giữa hai lượt (trừ chữ s lẻ, đọc cạnh nhau)")
    for name in kept[0]:
        for key in kept[0][name]:
            if kept[0][name][key] != kept[1][name][key]:
                print(f"  {name} · {key}:\n      1: {kept[0][name][key]}\n      2: {kept[1][name][key]}")

# Buổi thêm sau, chạy riêng: cúp điện 20 giây rồi mới mở lại.
LATE = [ROOT / "videos/07-who-holds-the-book/late-reopen.json", ROOT / "labs/07-who-holds-the-book/artifacts/late-reopen-run2.json"]
for path in [] if sys.argv[1:] else LATE:
    data = json.loads(path.read_text())
    java = data["rounds"]["mo-lai-sau-20-giay"]
    mark = {e["what"]: e["ms"] for e in data["events"] if e["event"] == "MARK"}
    got = next(e["ms"] for e in data["events"] if e["event"] == "ASSIGNED" and e["who"] == "2-khoa-lai")
    assert data["passed"] and got - mark["mo 2-khoa-lai"] == java["waited_since_open_ms"] and got - mark["cup-dien"] == java["waited_since_cut_ms"]
    print(f"\n-- mo-lai-sau-20-giay ({data['run']}): mở lại sau {sec(mark['mo 2-khoa-lai'] - mark['cup-dien'])}, đợi {sec(got - mark['mo 2-khoa-lai'])}, tổng từ lúc cúp điện {sec(got - mark['cup-dien'])}")
