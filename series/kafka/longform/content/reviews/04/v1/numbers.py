"""Đếm lại số liệu bài 04 từ JSON, độc lập với phần tổng kết của Java, rồi đối chiếu hai bên.

python3 numbers.py [lượt-1.json] [lượt-2.json]
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FILES = sys.argv[1:] or [ROOT / "videos/04-same-name/replay.json", ROOT / "labs/04-same-name/artifacts/replay-run2.json"]


def median(values):
    return sorted(values)[len(values) // 2]


def pick(ev, event, who=None, start=None):
    return [e for e in ev if e["event"] == event and (who is None or e["who"] == who) and (start is None or e["who"].startswith(start))]


def totals(rows):
    out = Counter()
    for customer, points in rows:
        out[customer] += points
    return out


def wrong(truth, got):
    return sum(truth[k] != got[k] for k in truth)


def pauses(ev, step_start, step_end):
    """Mỗi bếp dừng bao lâu quanh một lần chia lại: từ REVOKED tới ASSIGNED kế tiếp của chính nó."""
    out = {}
    for who in sorted({e["who"] for e in ev if e["who"].startswith("bep")}):
        lost = None
        for e in ev:
            if e["who"] != who or not step_start <= e["ms"] <= step_end:
                continue
            if e["event"] == "REVOKED" and e["partitions"]:
                lost = (e["ms"], e["partitions"])
            elif e["event"] == "ASSIGNED" and lost:
                out[who] = (e["ms"] - lost[0], lost[1], e["holding"])
                lost = None
    return out


for n, path in enumerate(FILES, 1):
    data = json.loads(Path(path).read_text())
    assert data["passed"]
    print(f"\n######## Lượt {n}: {data['run']} | {data['runtime']} | {data['seconds']} giây")
    by = {name: [e for e in data["events"] if e["round"] == name] for name in data["rounds"]}
    print("cấu hình client:", Counter((e["group.protocol"], e["partition.assignment.strategy"].replace("class org.apache.kafka.clients.consumer.", ""), e["auto.offset.reset"], e["set_by_lab"])
                                      for ev in by.values() for e in pick(ev, "CONFIG")))
    order_no = lambda e: int(e["order"][3:])

    # a
    for name in ("khong-ai-doc-lai", "co-nguoi-doc-lai"):
        ev, java = by[name], data["rounds"][name]
        sent = {e["order"]: e for e in pick(ev, "SENT")}
        evening = [e for e in pick(ev, "COOKED", start="bep-")]
        zero = min(e["ms"] for e in pick(ev, "SENT", "khach"))
        assert len(evening) == len({e["order"] for e in evening}) == java["evening_cooked"] == 480
        assert not [e for e in pick(ev, "REVOKED", start="bep-") if zero <= e["ms"] <= max(c["ms"] for c in evening)]
        wait = sorted(e["ms"] - sent[e["order"]]["ms"] for e in evening)
        print(f"\n== {name}: bếp nấu {len(evening)} đơn tối; chờ giữa {median(wait)} ms, p95 {wait[int(len(wait) * .95)]}, lâu nhất {wait[-1]}; "
              f"xong sau {max(e['ms'] for e in evening) - zero}; bếp {dict(Counter(e['who'] for e in evening))}")
        points = pick(ev, "POINT", "tich-diem")
        assert len(points) == len({e["order"] for e in points}) == java["points_read"]
        if points:
            old = [e for e in points if order_no(e) <= 3000]
            during = [e for e in evening if old[0]["ms"] <= e["ms"] <= old[-1]["ms"]]
            w = [e["ms"] - sent[e["order"]]["ms"] for e in during]
            print(f"   tích điểm đọc {len(points)}: {len(old)} đơn cũ từ {old[0]['ms'] - zero} tới {old[-1]['ms'] - zero} ms; trong lúc đó bếp nấu {len(during)} đơn, chờ giữa {median(w)}, lâu nhất {max(w)}")
            print("   offset đầu tiên đọc:", {p: min(e["offset"] for e in points if e["partition"] == p) for p in range(3)}, "đơn cũ theo quyển", dict(Counter(e["partition"] for e in old)))

    # b
    ev, java = by["trung-ten"], data["rounds"]["trung-ten"]
    cooked = {e["order"]: e for e in pick(ev, "COOKED", start="bep-")}
    taken = {e["order"]: e for e in pick(ev, "POINT", "tich-diem-trung-ten")}
    own = {e["order"]: e for e in pick(ev, "POINT", "tich-diem-ten-rieng")}
    assert len(pick(ev, "COOKED")) == len(cooked) == java["cooked"] and len(taken) == java["same_name_points_read"] and len(own) == 510
    assert not cooked.keys() & taken.keys() and len(cooked) + len(taken) == 510
    print("\n== trung-ten")
    for s in pick(ev, "SNAPSHOT"):
        print("   ai cầm gì:", s["holding"], s["type"], s["assignor"])
    for label, lo, hi in (("trưa", 1, 240), ("tối", 241, 480), ("khuya", 481, 510)):
        print(f"   đơn {label}: bếp {sum(lo <= int(o[3:]) <= hi for o in cooked)}, tích điểm trùng tên {sum(lo <= int(o[3:]) <= hi for o in taken)}")
    print(f"   không ai nấu: {510 - len(cooked)} đơn, ví dụ {sorted(taken)[:4]}; quyển {dict(Counter(e['partition'] for e in taken.values()))}; dòng đầu nó nhận: "
          f"{min((e['offset'], e['partition']) for e in taken.values())}")
    stop = pick(ev, "STOP", "tich-diem-trung-ten")[0]["ms"]
    print(f"   sau khi tắt nó, bếp nấu {sum(e['ms'] > stop for e in cooked.values())} đơn, không đơn nào trong số bị lấy; theo dõi thêm {max(e['ms'] for e in own.values()) - stop} ms")
    print("   khách ăn tối không có món:", len({e["customer"] for e in taken.values()}), "khách")

    # b2
    ev, java = by["keo-dai-cua-bep"], data["rounds"]["keo-dai-cua-bep"]
    before = [e["order"] for w in ("bep-1", "bep-2") for e in pick(ev, "COOKED", w)]
    after = pick(ev, "COOKED", "bep-1b") + pick(ev, "COOKED", "bep-2b")
    assert len(before) == len(set(before)) == 240 and {e["order"] for e in after} == set(before) and len(after) == java["cooked_again_after_reopen"]
    refused, moved = pick(ev, "RESET_REFUSED")[0], pick(ev, "RESET")[0]
    assert refused["ms"] < min(e["ms"] for e in pick(ev, "STOP", start="bep-")) and max(e["ms"] for e in pick(ev, "STOPPED", "bep-2")) <= moved["ms"]
    print(f"\n== keo-dai-cua-bep: nấu {len(before)}; bếp đang mở thì bị từ chối ({refused['error']}); tắt bếp, dời được về {moved['offsets']}; mở lại nấu lại {len(after)} đơn trong "
          f"{max(e['ms'] for e in after) - min(e['ms'] for e in after)} ms, khách không gửi thêm đơn nào")

    # d
    ev, java = by["tinh-lai"], data["rounds"]["tinh-lai"]
    first = {}
    for e in pick(ev, "POINT", "tinh-rieng-tu-dau"):
        first[e["order"]] = e
    assert len(first) == 600
    truth = totals((e["customer"], 1) for e in first.values())
    good, bad = pick(ev, "POINT", "ban-dung"), pick(ev, "POINT", "ban-loi")
    main = good + bad
    assert len(main) == len({e["order"] for e in main}) == 600
    marks = pick(ev, "MARKS")[0]
    lost = [e for e in bad if e["points"] == 0]
    total = lambda rows: totals((e["customer"], e["points"]) for e in rows)
    assert all(e["dish"] == "Bún chả" for e in lost) and wrong(truth, total(main)) == java["customers_wrong_before"]
    early = [e for e in bad if e["sent_at"] < marks["new_up_at"]]
    print(f"\n== tinh-lai: bản đúng {len(good)}, bản lỗi {len(bad)}, đơn không được điểm {len(lost)}, khách sai điểm {wrong(truth, total(main))}/{len(truth)}; "
          f"tắt bản cũ tới lúc bản lỗi cầm sổ {marks['new_up_at'] - marks['stop_old_at']} ms")
    print(f"   đơn ghi trước lúc bản lỗi cầm sổ mà vẫn bị nó tính: {len(early)}, trong đó mất điểm {sum(e['points'] == 0 for e in early)}")
    sms = pick(ev, "SMS", "ban-dung") + pick(ev, "SMS", "ban-loi")
    print("   tin nhắn ban đầu:", len(sms))
    for name in ("tinh-rieng", "tinh-rieng-moc-muon", "tinh-rieng-tu-dau"):
        redo = pick(ev, "POINT", name)
        ids = {e["order"] for e in redo}
        fixed = [e for e in main if e["order"] not in ids] + redo
        left = [e for e in fixed if e["points"] == 0]
        assert wrong(truth, total(fixed)) == java[name + "_customers_wrong"] and len(redo) == java[name + "_read"]
        print(f"   {name}: đọc {len(redo)}, tua tới {[(s['partition'], s['offset'], s['end']) for s in pick(ev, 'SEEK', name)]}, tin nhắn {len(pick(ev, 'SMS', name))}, "
              f"còn {len(left)} đơn mất điểm, {wrong(truth, total(fixed))} khách sai; mất {redo[-1]['ms'] - redo[0]['ms']} ms")
    again = pick(ev, "POINT", "tua-tai-cho")
    told = {e["order"] for e in sms}
    twice = [e for e in pick(ev, "SMS", "tua-tai-cho") if e["order"] in told]
    piled = total(main + again)
    assert wrong(truth, piled) == java["in_place_customers_wrong"] and len(twice) == java["in_place_sms_second_time"]
    print(f"   tua tại chỗ: đọc {len(again)}, tổng điểm {sum(piled.values())} thay vì 600, khách sai {wrong(truth, piled)}/{len(truth)}, dư nhiều nhất {max(piled[k] - truth[k] for k in truth)}; "
          f"tin nhắn {len(pick(ev, 'SMS', 'tua-tai-cho'))}, {len(twice)} tin báo lần hai cho cùng đơn, tới {len({e['customer'] for e in twice})} khách")
    for e in pick(ev, "RESET_REFUSED") + pick(ev, "RESET"):
        print("   ", e["event"], e["group"], e.get("error"), e.get("message"), e.get("offsets"))

    # c
    idle_new = Counter()
    for name in [k for k in by if k.startswith("vao-dan")]:
        ev, java = by[name], data["rounds"][name]
        cooked = pick(ev, "COOKED")
        assert len({e["order"] for e in cooked}) == 500 == java["cooked_distinct"]
        sent = {e["order"]: e for e in pick(ev, "SENT")}
        wait = [e["ms"] - sent[e["order"]]["ms"] for e in cooked]
        shots = pick(ev, "SNAPSHOT")
        print(f"\n== {name}: {shots[0]['type']} / {java['assignor']}; dòng nấu {len(cooked)} cho 500 đơn; chờ lâu nhất {max(wait)} ms")
        last = 0
        for i, s in enumerate(shots, 1):
            moved = ""
            if i > 1:
                old = {p: w for w, ps in shots[i - 2]["holding"].items() for p in ps}
                new = {p: w for w, ps in s["holding"].items() for p in ps}
                moved = f"đổi chủ {sum(old[p] != new[p] for p in range(3))}/3"
            touched = pauses(ev, last, s["ms"])
            print(f"   {s['members']} bếp: {s['holding']} {moved}; bị thu sổ: {({w: f'{p[1]} thu, {p[0]} ms sau cầm {p[2]}' for w, p in touched.items()})}")
            last = s["ms"]
        four = shots[3]["holding"]
        if shots[0]["type"] == "Classic":  # RangeAssignor xếp theo mã thành viên, mã này ngẫu nhiên.
            member = {e["who"]: e["member"] for e in pick(ev, "ASSIGNED", start="bep-")}
            for s in shots:
                line = [s["holding"][w] for w in sorted(s["holding"], key=member.get)]
                assert line == {1: [[0, 1, 2]], 2: [[0, 1], [2]], 3: [[0], [1], [2]], 4: [[0], [1], [2], []]}[s["members"]] or (s["members"] == 3 and line == [[0], [1], [2]])
        idle = [w for w, p in four.items() if not p]
        assert len(idle) == 1
        idle_new[(shots[0]["type"], "người mới" if idle == ["bep-4"] else "người cũ")] += 1
        print(f"   bốn bếp: {idle[0]} ngồi không; {java['left']} nghỉ")
        gone = pick(ev, "STOP", java["left"])[0]["ms"]
        for e in ev:
            if e["event"] == "ASSIGNED" and e["ms"] > gone and e["partitions"] and e["who"] == idle[0]:
                print(f"   {idle[0]} cầm {e['holding']} sau {e['ms'] - gone} ms")
                break
    print("\nai ngồi không khi có bốn bếp:", dict(idle_new))

    # e
    ev, java = by["mot-thang"], data["rounds"]["mot-thang"]
    ages = {e["order"]: e["days_ago"] for e in pick(ev, "SENT")}
    print("\n== mot-thang:", [(e["name"], e["value"], e["source"]) for e in pick(ev, "TOPIC_CONFIG")], pick(ev, "CLEANED")[0]["first_offsets"])
    for who in ("doc-tu-dau", "doc-tu-30-ngay-truoc"):
        got = pick(ev, "POINT", who)
        assert len(got) == java[who + "_read"]
        print(f"   {who}: {len(got)}/600 đơn, từ {max(ages[e['order']] for e in got)} ngày trước tới {min(ages[e['order']] for e in got)} ngày trước")


# Sổ đang dư sau khi tua tại chỗ có gỡ được bằng bản nháp tính từ đầu sổ không? Cùng phép thay dòng như phần tổng kết.
for _path in FILES:
    _d = json.loads(Path(_path).read_text())
    _e = [e for e in _d["events"] if e["round"] == "tinh-lai" and e["event"] == "POINT"]
    _truth = {(e["order"]): e["customer"] for e in _e if e["who"] == "tinh-rieng-tu-dau"}
    _book = [e for e in _e if e["who"] in ("ban-dung", "ban-loi", "tua-tai-cho")]
    _draft = {e["order"]: e["points"] for e in _e if e["who"] == "tinh-rieng-tu-dau"}
    def _wrong(rows):
        total = {}
        for customer, points in rows:
            total[customer] = total.get(customer, 0) + points
        want = {}
        for customer in _truth.values():
            want[customer] = want.get(customer, 0) + 1
        return sum(total.get(c, 0) != n for c, n in want.items()), total.get("KH-36")
    before = _wrong([(e["customer"], e["points"]) for e in _book])
    kept = [(e["customer"], e["points"]) for e in _book if e["order"] not in _draft]
    after = _wrong(kept + [(_truth[o], p) for o, p in _draft.items()])
    print("Sổ đang dư, khách sai và điểm khách 36:", before, "→ thay bằng bản nháp từ đầu sổ:", after)
