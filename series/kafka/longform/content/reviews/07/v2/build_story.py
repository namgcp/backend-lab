"""FINAL.md + lượt chạy thật -> story.json, evidence.json, pacing.json của bài 07."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[6] / "tools/longform"))
from script import LONG, obs, write

SLUG = "07-who-holds-the-book"
run = json.loads((LONG / "videos" / SLUG / "rebalance.json").read_text())
late = json.loads((LONG / "videos" / SLUG / "late-reopen.json").read_text())
R = {**run["rounds"], **late["rounds"]}


def sec(ms):
    return f"{ms / 1000:.1f} giây".replace(".", ",")


def books(k):
    return f"quyển của Khoa nằm không {sec(R[k]['khoa_book_idle']['ms'])}; quyển của anh Sơn {sec(R[k]['son_book_idle']['ms'])}"


def times(k):
    n = R[k]["batch_cooked_times"].values()
    return f"mỗi đơn nấu {min(n)}" + (f" tới {max(n)}" if max(n) > min(n) else "") + f" lần, {R[k]['left_by_poll_timeout'] // 2} cảnh báo quá giờ"


slow, wait = R["don-lau"], [R[k]["idle_when_joining"][0]["ms"] for k in ("them-nguoi", "them-nguoi-hop-tac")]
focus = [e for e in run["events"] if e["round"] == "don-lau" and e.get("order") == slow["focus_order"]]
started, done = (sum(e["event"] == x for e in focus) for x in ("START", "DONE"))
assert done == slow["batch_cooked_times"][str(slow["focus_order"])]
observations = [
    obs("Mất điện, mở lại liền", "một bếp, hạn chờ 45 giây", f"đợi {sec(R['mo-lai-mot-minh']['waited_since_open_ms'])}"),
    obs("Mất điện, 20 giây sau mới mở", "một bếp, hạn chờ 45 giây", f"đợi {sec(R['mo-lai-sau-20-giay']['waited_since_open_ms'])}, tính từ lúc mất điện là {sec(R['mo-lai-sau-20-giay']['waited_since_cut_ms'])}"),
    obs("Khoa mất điện, mở lại liền, chia mặc định", "hai bếp", books("chet-roi-mo-lai")),
    obs("Khoa mất điện, mở lại liền, chia hợp tác", "hai bếp", books("chet-roi-mo-lai-hop-tac")),
    obs("Khoa mất điện, mở lại với bảng tên", "hai bếp", books("bang-ten-mo-lai")),
    obs("Đeo bảng tên, tắt đàng hoàng, về hẳn", "hai bếp", f"quyển của Khoa nằm không {sec(R['bang-ten-nghi']['khoa_book_idle']['ms'])}"),
    obs("Không bảng tên, tắt đàng hoàng", "hai bếp", f"quyển của Khoa nằm không {sec(R['tat-dang-hoang']['khoa_book_idle']['ms'])}"),
    obs("Hạ hạn chờ còn 6 giây, mất điện", "nhịp báo 2 giây", f"quyển của Khoa nằm không {sec(R['chet-sau-giay']['khoa_book_idle']['ms'])}"),
    obs("Đứng hình 12 giây, hạn chờ 6 giây", "nhịp báo 2 giây", f"đơn dở nấu {R['dung-hinh-6']['frozen_order_cooked']} lần"),
    obs("Đứng hình 12 giây, hạn chờ 45 giây", "nhịp báo 3 giây", f"đơn dở nấu {R['dung-hinh-45']['frozen_order_cooked']} lần"),
    obs("Món 15 giây, giới hạn 10 giây", f"nhìn {slow['watched_s']} giây", f"bắt tay {started} lần, xong {done} lần, dải chưa qua; {len(slow['never_cooked'])} đơn quyển kia chưa ai nấu"),
    obs("Món 15 giây, giới hạn 30 giây", "cùng buổi", times("don-lau-noi-gio")),
    obs("Mười món 1,5 giây, mẻ mười, giới hạn 10 giây", "nhìn 45 giây", times("me-muoi")),
    obs("Mười món 1,5 giây, mẻ ba, giới hạn 10 giây", "cùng buổi", times("me-ba")),
    obs("Mười món 1,5 giây, báo từng đơn", "mẻ mười, giới hạn 10 giây", times("me-muoi-record")),
    obs("Có người mới vào khi Khoa dở món 15 giây", "ba quyển, giới hạn 5 phút", f"anh Sơn đứng {sec(wait[0])}; chia hợp tác: {sec(wait[1])}, tức là không nghỉ")]
rounds = set(R) - {"them-tay"}
events = [e for e in [*run["events"], *late["events"]] if e["round"] in rounds and e["event"] not in ("CONFIG", "CONTAINER", "LOG", "SAID", "SENT")]
write(HERE, SLUG, "who_holds_the_book", "B", "Chú Thịnh gọi một nồi bò kho, bếp bưng ra nồi thứ tư",
      "B được 3/4 phiếu (A 1) và điểm trung bình cao nhất. Mượn bức vách và cảnh Khoa bấm đốt tay của A, câu “càng đỡ càng chết” của C.", run, events, observations)
