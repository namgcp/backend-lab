"""FINAL.md + lượt chạy thật -> story.json, evidence.json, pacing.json của bài 08."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[6] / "tools/longform"))
from script import LONG, obs, write

SLUG = "08-lost-or-twice"
run = json.loads((LONG / "videos" / SLUG / "crash.json").read_text())
R = run["rounds"]


def sec(ms):
    return f"{ms / 1000:.1f} giây".replace(".", ",")


def got(k):
    two, none = R[k]["got_two"], R[k]["got_none"]
    names = lambda xs: "đơn " + ", ".join(map(str, xs))
    return "; ".join([names(two) + " hai phần"] * bool(two) + [names(none) + " không có gì"] * bool(none)) or "khách nào cũng một phần"


def crash(what, k):
    r = R[k]
    return obs(what, f"Kafka giao lại {len(r['came_again'])} đơn, bếp bỏ qua {len(r['skipped'])}", got(k))


def cleared(what, *names):
    return obs(what, "150 đơn tới một lượt, ba quyển", "; ".join(f"{R[k]['people']} người {sec(R[k]['cleared_ms'])}" for k in names))


# Khách đầu tiên tới sau khi bếp đã cầm lại quyển.
ev = [e for e in run["events"] if e["round"] == "tat-roi-mo"]
back = next(e["ms"] for e in ev if e["event"] == "ASSIGNED" and e["who"] == "khoa-lai")
first = min((e for e in ev if e["event"] == "SENT" and e["ms"] > back), key=lambda e: e["ms"])
waited = min(e["ms"] for e in ev if e["event"] == "SERVED" and e["order"] == first["order"]) - first["ms"]
count = lambda kind: len({e["order"] for e in ev if e["event"] == kind and e["ms"] <= back})
piled = count("SENT") - count("SERVED")
assert 28_000 < waited < 32_000 and piled == 181, (waited, piled)

observations = [
    crash("Báo từng đơn, chết lúc vừa cầm đơn", "sau-cam-don"),
    crash("Báo từng đơn, chết lúc đang nấu", "sau-dang-nau"),
    crash("Báo từng đơn, chết khi đã bưng chưa báo", "sau-bung-roi"),
    crash("Báo trước rồi mới nấu, chết lúc chưa nấu", "truoc-bao-roi-chua-nau"),
    crash("Báo trước rồi mới nấu, chết lúc đang nấu", "truoc-dang-nau"),
    crash("Báo cả mẻ, không ghi gì", "so-khong"),
    crash("Bưng rồi ghi, chết khi đã ghi", "so-co"),
    crash("Bưng rồi ghi, chết ở giữa", "so-bung-truoc"),
    crash("Ghi rồi bưng, chết ở giữa", "so-ghi-truoc"),
    crash("Kệ đánh số, chết trước khi đặt", "ke-truoc-khi-dat"),
    crash("Kệ đánh số, chết khi đã đặt", "ke-dat-roi"),
    obs("Cúp điện rồi mở lại liền", "mỗi giây bốn khách, hạn chờ 45 giây", f"{sec(R['tat-roi-mo']['nobody_held_ms'])} không ai cầm quyển, {piled} đơn tồn, dọn thêm {sec(R['tat-roi-mo']['cleared_after_ms'])}"),
    obs("Khách đầu tiên tới sau khi bếp có quyển", "cùng buổi", f"đợi {sec(waited)}"),
    obs("Một trăm đơn nhanh và ba đơn có một đơn lâu", "hai quyển, mỗi quyển một bếp", "khách cuối đợi " + " và ".join(map(sec, R["tram-voi-ba"]["longest_wait_ms"]))),
    cleared("Đơn chia đều", "don-deu-1", "don-deu-3", "don-deu-4"),
    cleared("Mọi đơn cùng một khách", "mot-khach-1", "mot-khach-3"),
    cleared("Mọi bếp chung một lò", "chung-lo-1", "chung-lo-3"),
    obs("Một đơn từ lúc bắt tay tới lúc bưng, chung lò", "một người, rồi ba người", f"{sec(R['chung-lo-1']['one_order_ms'])}, rồi {sec(R['chung-lo-3']['one_order_ms'])}"),
    obs("Khách đông hơn tay, gọi thêm hai người", "mỗi giây mười hai khách", f"một mình 20 giây tồn {R['khach-don-hon-tay']['lag_after_20s_alone']}, cao nhất {R['khach-don-hon-tay']['top_lag']}, hết dồn sau {sec(R['khach-don-hon-tay']['cleared_after_ms'])}")]
kept = ("MARK", "POINT", "ASSIGNED", "REVOKED", "SERVED", "NOTED", "SKIP", "REPORTED", "LAG", "TABLE")
rounds = set(R) - {"cung-lag", "don-deu-2", "sau-bao-roi", "truoc-cam-don", "truoc-bung-roi"}
events = [e for e in run["events"] if e["round"] in rounds and e["event"] in kept]
write(HERE, SLUG, "lost_or_twice", "A", "Khoa vừa buông tay khỏi tô thì đèn tắt, khách có hai tô",
      "A được 3/4 phiếu (B 1). Mượn anh Sơn mài dao, đi theo khay bánh và cuộc gọi từ hầm xe của B, câu “đang kẹt ở đâu vậy em” của C.", run, events, observations)
