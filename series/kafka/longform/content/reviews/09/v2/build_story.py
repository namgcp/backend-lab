"""FINAL.md + lượt chạy thật -> story.json, evidence.json, pacing.json của bài 09."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[6] / "tools/longform"))
from script import LONG, obs, write

SLUG = "09-did-it-arrive"
run = json.loads((LONG / "videos" / SLUG / "send.json").read_text())
R = run["rounds"]


def sec(ms):
    return f"{ms / 1000:.1f} giây".replace(".", ",")


def told(k):
    ok, bad = R[k]["told_ok"], R[k]["told_error"]
    return ", ".join([f"{ok} được báo đã nhận"] * bool(ok) + [f"{bad} bị báo lỗi"] * bool(bad))


def book(what, k, more=""):
    return obs(what, told(k), f"{len(R[k]['lines'])} dòng trong quyển{more}")


def menu(what, k):
    return obs(what, told(k), f"khách xem thực đơn đợi {sec(R[k]['menu_ms khach-xem'])}")


a, b = R["chua-toi"], R["toi-roi-mat-dap"]
assert (a["book_when_told"], b["book_when_told"], len(R["mat-mai-acks-1"]["lines"]), len(R["im-acks-0"]["lines"])) == (0, 1, 9, 6)
observations = [
    book("Mạng đứt tám giây, mặc định", "rot-ngan", f", lâu nhất {sec(R['rot-ngan']['longest_ok_ms'])}"),
    obs("Mạng đứt lâu, mặc định", told("rot-hai-phut"), f"báo lỗi sau {sec(R['rot-hai-phut']['longest_wait_ms'])}"),
    book("Đứt cả hai chiều, hạn sáu giây, bấm lại", "chua-toi", f", lúc báo lỗi {a['book_when_told']} dòng, {a['served']} tô"),
    book("Chỉ mất lời đáp, hạn sáu giây, bấm lại", "toi-roi-mat-dap", f", lúc báo lỗi {b['book_when_told']} dòng, {b['served']} tô"),
    obs("Lần bấm đầu bị mất lời đáp", "tới Kafka " + str(b["requests_reached_kafka"] - 1) + " lần", "1 dòng"),
    book("Bấm một lần, acks một, mất mọi lời đáp", "mat-mai-acks-1"),
    book("Tám khách, mặc định, mất một lời đáp", "mot-lan-mac-dinh"),
    book("Tám khách, acks một, mất một lời đáp", "mot-lan-acks-1"),
    book("Mười hai khách, acks số không, mạng câm", "im-acks-0"),
    book("Mười hai khách, mặc định, mạng câm", "im-acks-all", f", lâu nhất {sec(R['im-acks-all']['longest_ok_ms'])}"),
    book("Bấm ba lần, mỗi lần một mã", "sot-ruot-ma-moi", f", {R['sot-ruot-ma-moi']['served']} tô"),
    book("Bấm ba lần, cùng một mã", "sot-ruot-cung-ma", f", {R['sot-ruot-cung-ma']['served']} tô"),
    book("Mất lời đáp, bấm lại cùng một mã", "toi-roi-cung-ma", f", {R['toi-roi-cung-ma']['served']} tô"),
    menu("Mạng đứt mười lăm giây, bốn luồng", "web-dang-chay"),
    menu("Như trên, cho send đứng tối đa một giây", "web-dung-mot-giay"),
    menu("Ứng dụng vừa mở, chưa gặp được Kafka", "web-moi-mo"),
    book("Lỗi ném ngay tại lời gọi: bộ đệm đầy", "bo-dem-day", ", đơn bị ném lỗi không có trong quyển"),
    book("Lỗi ném ngay tại lời gọi: đơn quá to", "don-qua-to", ", đơn bị ném lỗi không có trong quyển")]
for k in ("bo-dem-day", "don-qua-to"):
    assert len(R[k]["lines"]) == R[k]["told_ok"]
kept = ("PRESSED", "SEND_CALLED", "SEND_RETURNED", "SEND_THREW", "TOLD", "NET", "REQUEST_PASSED", "REQUEST_LOST", "REPLY_CUT", "REPLY_PASSED",
        "SERVED", "SKIP", "MENU_ASKED", "MENU_GOT", "BOOK", "BOOK_COUNT", "MARK")
rounds = set(R) - {"bo-dem-day", "don-qua-to", "rot-dai", "rot-dai-nho-dia-chi", "mot-lan-tat-chong-trung"}
events = [e for e in run["events"] if e["round"] in rounds and e["event"] in kept]
write(HERE, SLUG, "did_it_arrive", "B", "Hai tấm ảnh cùng một câu lỗi, một tô rồi hai tô",
      "Hòa hai phiếu với A; hai người nghe đều chọn B. Mượn cuộc gọi “em chưa biết” và ví dụ mất tiếng của A, tờ giấy “xong” và chuyện tích điểm của C.", run, events, observations)
