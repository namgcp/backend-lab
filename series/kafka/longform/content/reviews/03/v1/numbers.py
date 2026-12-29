"""Đếm lại số liệu bài 03 từ JSON, độc lập với phần tổng kết của Java, rồi đối chiếu hai bên.

python3 numbers.py [lượt-1.json] [lượt-2.json]
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FILES = sys.argv[1:] or [ROOT / "videos/03-which-key/keys.json", ROOT / "labs/03-which-key/artifacts/keys-run2.json"]
STEPS = ["dat", "them", "huy"]


def runs_of(values):
    out = []
    for v in values:
        if out and out[-1][0] == v:
            out[-1][1] += 1
        else:
            out.append([v, 1])
    return out


for n, path in enumerate(FILES, 1):
    data = json.loads(Path(path).read_text())
    assert data["passed"]
    print(f"\n######## Lượt {n}: {data['run']} | {data['runtime']}")
    for name, java in data["rounds"].items():
        ev = [e for e in data["events"] if e["round"] == name]
        sent = sorted((e for e in ev if e["event"] == "SENT"), key=lambda e: e["ms"])
        cooked = sorted((e for e in ev if e["event"] == "COOKED"), key=lambda e: e["seq"])
        s = {(e["order"], e["action"]): e for e in sent}
        c = {(e["order"], e["action"]): e for e in cooked}
        assert len(s) == len(sent) == len(cooked) == len(c) == java["lines"] and s.keys() == c.keys()
        assert all(s[k]["partition"] == c[k]["partition"] and s[k]["offset"] == c[k]["offset"] for k in s)
        zero = sent[0]["ms"]
        end = max(e["ms"] for e in cooked) - zero
        wait = {k: c[k]["ms"] - s[k]["ms"] for k in s}
        assert end == java["finished_ms"] and max(wait.values()) == java["longest_wait_ms"]
        print(f"\n== {name}: xong sau {end} ms; quyển {java['per_partition']}; bếp {java['per_kitchen']}; "
              f"chờ lâu nhất {max(wait.values())} ms; hàng chờ dài nhất {java['longest_queue']}")
        busy = Counter()
        for e in cooked:
            busy[e["who"]] += e["start_ago"]
        print("   bếp có việc, % buổi:", {b: round(100 * t / end) for b, t in sorted(busy.items())})
        orders = defaultdict(dict)
        for (o, a), e in c.items():
            orders[o][a] = e
        if len(next(iter(orders.values()))) == 3:
            split = [o for o, x in orders.items() if len({e["partition"] for e in x.values()}) > 1]
            wrong = [o for o, x in orders.items() if not x["dat"]["seq"] < x["them"]["seq"] < x["huy"]["seq"]]
            cancel = [o for o, x in orders.items() if x["huy"]["seq"] < x["dat"]["seq"]]
            add = [o for o, x in orders.items() if x["them"]["seq"] < x["dat"]["seq"]]
            opened = sorted(e["order"] for e in ev if e["event"] == "STILL_OPEN")
            assert sorted(cancel) == opened and set(wrong) <= set(split)
            assert [len(split), len(wrong), len(cancel), len(add)] == [java[k] for k in ("orders_split", "orders_wrong", "cancel_before_place", "add_before_place")]
            print(f"   lạc quyển {len(split)}/240; sai thứ tự {len(wrong)}; hủy trước đặt {len(cancel)} (món vẫn ra {len(opened)}); thêm trước đặt {len(add)}")
            for o in sorted(cancel)[:3]:
                print("   ví dụ", o, [(a, f"bấm {s[o, a]['ms'] - zero}", f"quyển {c[o, a]['partition']} dòng {c[o, a]['offset']}",
                                      f"làm xong {c[o, a]['ms'] - zero}", c[o, a]["outcome"]) for a in STEPS])
        if name.startswith("trong"):
            for app in sorted({e["who"] for e in sent}):
                print(f"   {app} ghi liền [quyển, số dòng]:", runs_of(e["partition"] for e in sent if e["who"] == app))
        if name.startswith("cong-ty"):
            hot = java["busiest_company_partition"]
            print("   công ty theo quyển", java["company_per_partition"], "| tầng", java["floors"])
            print(f"   suất công ty bị suất đặt sau vượt: {java['company_overtakes']}/100; trong cùng tầng: {java['company_overtakes_in_floor']}")
            walk = [k for k in s if s[k]["floor"] == 0]
            same = [k for k in walk if str(s[k]["partition"]) == hot]
            other = [k for k in walk if str(s[k]["partition"]) != hot]
            assert max(wait[k] for k in same) == java["walkin_same_book_longest_wait_ms"]
            print(f"   chờ lâu nhất: công ty {java['company_longest_wait_ms']}; khách lẻ quyển {hot} {max(wait[k] for k in same)} ({len(same)} khách); "
                  f"khách lẻ quyển khác {max(wait[k] for k in other)} ({len(other)} khách); lẻ chờ quá 1 giây {sum(wait[k] > 1000 for k in walk)}")
            worst = max(same, key=lambda k: wait[k])
            near = min(other, key=lambda k: abs(s[k]["ms"] - s[worst]["ms"]))
            for k in (worst, near):
                print("   ví dụ khách lẻ", k[0], f"quyển {s[k]['partition']} bấm {s[k]['ms'] - zero} chờ {wait[k]}")
        for e in ev:
            if e["event"] in ("PAUSED", "GROWN", "RESUMED") or (e["event"] == "ASSIGNED" and e["partitions"] == [3]):
                print("   mốc", e["ms"] - zero, e["who"], e["event"])
        if "keys_moved_3_to_4" in java:
            print("   ", {k: v for k, v in java.items() if k.startswith(("keys", "sent_", "orders_open", "last_", "first_"))})
            three = {e["key"]: e["partition"] for e in sent if e["known_partitions"] == 3}
            four = {e["key"]: e["partition"] for e in sent if e["known_partitions"] == 4}
            both = three.keys() & four.keys()
            print(f"   đơn có dòng gửi cả trước lẫn sau khi máy chủ biết quyển mới: {len(both)}, đổi quyển {sum(three[k] != four[k] for k in both)}")
            new = [e for e in cooked if e["partition"] == 3]
            print(f"   dòng ở quyển mới: {len(new)}, dòng đầu làm xong lúc {new[0]['ms'] - zero}")
            moved = Counter((c[o, "dat"]["partition"], c[o, "huy"]["partition"]) for o in wrong)
            print("   đơn sai thứ tự đi từ quyển (đặt) sang quyển (hủy):", dict(moved))
            ready = min(e["ms"] for e in ev if e["event"] == "ASSIGNED" and e["partitions"] == [3])
            for b in sorted(busy):
                before = [e["ms"] for e in cooked if e["who"] == b and e["ms"] <= ready]
                if before:
                    print(f"   {b} đứng chờ chia lại quyển {ready - max(before)} ms")
