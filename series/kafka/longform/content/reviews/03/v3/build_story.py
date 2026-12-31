"""FINAL.md + lượt chạy thật -> story.json, evidence.json, pacing.json của bài 03."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[6] / "tools/longform"))
from script import LONG, obs, write

SLUG = "03-which-key"
run = json.loads((LONG / "videos" / SLUG / "keys.json").read_text())
R, sec = run["rounds"], lambda ms: f"{ms / 1000:.2f} giây"
books = lambda r: " / ".join(str(v) for v in R[r]["per_partition"].values())
bad = lambda r: f"{R[r]['orders_split']} đơn lạc partition; {R[r]['orders_wrong']} sai thứ tự; {R[r]['dishes_after_cancel']} đã hủy mà món vẫn ra"
company = lambda r: (f"partition {books(r)}; công ty chờ lâu nhất {sec(R[r]['company_longest_wait_ms'])}; "
                     f"{R[r]['company_overtakes']}/100 suất bị vượt, {R[r]['company_overtakes_in_floor']} trong cùng tầng; "
                     f"{R[r]['walkin_waited_over_1s']} khách lẻ chờ quá 1 giây")
line = lambda r, o, a: next(e for e in run["events"] if e["round"] == r and e.get("order") == o and e.get("action") == a and e["event"] == "SENT")
spot = lambda r, o: "; ".join(f"{n} ở partition {line(r, o, a)['partition']} offset {line(r, o, a)['offset']}" for a, n in (("dat", "đặt"), ("them", "thêm"), ("huy", "hủy")))
observations = [
    obs("Key trống, một máy gửi", "240 đơn, 720 dòng", bad("trong-mot-may")),
    obs("Key trống, ba máy gửi", "240 đơn, 720 dòng", bad("trong-ba-may")),
    obs("Key là mã đơn, ba máy gửi", "240 đơn, 720 dòng", bad("ma-don")),
    obs("Một đơn sai, key trống", "DT-038", spot("trong-mot-may", "DT-038")),
    obs("Key là mã công ty", "240 suất", company("cong-ty-ma-cong-ty")),
    obs("Key là mã đơn", "240 suất", company("cong-ty-ma-don")),
    obs("Key là công ty và tầng", "240 suất", company("cong-ty-theo-tang")),
    obs("Giữ ba partition", "240 đơn", f"{bad('giu-ba-quyen')}; xong sau {sec(R['giu-ba-quyen']['finished_ms'])}"),
    obs("Thêm partition lúc đang chạy", "240 đơn", f"{R['them-quyen']['keys_moved_3_to_4']} key đổi chỗ; {bad('them-quyen')}; xong sau {sec(R['them-quyen']['finished_ms'])}"),
    obs("Một đơn sai lúc thêm partition", "DT-151", spot("them-quyen", "DT-151")),
    obs("Làm hết sổ cũ rồi mới thêm", "240 đơn", bad("lam-het-roi-them"))]
keep = ("ms", "round", "who", "event", "order", "action", "partition", "offset", "outcome", "floor", "key", "partitions", "known_partitions")
events = [{k: e[k] for k in keep if k in e} for e in run["events"] if e["event"] != "PRODUCER_CONFIG"]
write(HERE, SLUG, "which_key", "A", "Khách đã hủy từ sáng mà bếp vẫn nấu, dù dòng hủy có trong sổ và bếp đã đọc",
      "A được 3/4 phiếu, B 1 phiếu. Bản chốt mượn khách lẻ bị vạ lây của B và cách kể đơn đang dở của C.", run, events, observations)
