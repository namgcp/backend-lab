"""FINAL.md + lượt chạy thật -> story.json, evidence.json, pacing.json của bài 06."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[6] / "tools/longform"))
from script import LONG, obs, write

SLUG = "06-where-to-resume"
run = json.loads((LONG / "videos" / SLUG / "resume.json").read_text())
R = run["rounds"]


def result(k):
    r = R[k]
    twice, never = len(r["cooked_twice"]), len(r["never_cooked"])
    start = r["second_shift_first_order"]
    return (f"dải {'đã mất' if r['committed_when_reopened'] is None else 'sau đơn %d' % r['committed_when_reopened']}; "
            f"mở lại từ đơn {start or 'không đọc'}; nấu lại {twice}, không ai nấu {never}")


cut = "mất điện khi dở đơn 16"
rows = [
    ("Spring mặc định, xong mẻ mới báo", cut, "mat-dien-batch"),
    ("Báo trước khi nấu", cut, "mat-dien-bao-truoc"),
    ("Xong đơn nào báo đơn đó", cut, "mat-dien-record"),
    ("Spring mặc định", "tắt đàng hoàng khi dở đơn 16", "tat-dang-hoang"),
    ("Giao đơn cho luồng khác rồi trả về ngay", "100 đơn, mất điện khi dở đơn 76", "giao-viec-batch"),
    ("Bật tự lưu", "100 đơn, tắt đàng hoàng", "tat-dang-hoang-auto"),
    ("Nghỉ ngắn, đọc từ đầu", "10 đơn đặt trước", "nghi-ngan-earliest"),
    ("Nghỉ ngắn, đơn mới thôi", "10 đơn đặt trước", "nghi-ngan-latest"),
    ("Nghỉ dài, đọc từ đầu", "hạn giữ dải rút còn 1 phút", "nghi-dai-earliest"),
    ("Nghỉ dài, đơn mới thôi", "hạn giữ dải rút còn 1 phút", "nghi-dai-latest"),
    ("Dải còn, đầu sổ đã bị dọn, đơn mới thôi", "20 đơn chờ, 10 đơn đã dọn", "don-so-latest")]
observations = [obs(a, b, result(k)) for a, b, k in rows]
observations += [
    obs("Dặn none với tên chưa có dải", "10 đơn", f"không nấu đơn nào, {R['ten-moi-none']['warn_or_error_lines']} dòng cảnh báo hoặc lỗi"),
    obs("Mở lại sau mất điện, thời gian chờ mặc định", "một bếp", f"{R['mat-dien-45-giay']['second_shift_waited_ms'] / 1000:.1f} giây mới được giao sổ"),
    obs("Mở lại sau khi tắt đàng hoàng", "một bếp", f"{R['tat-dang-hoang']['second_shift_waited_ms'] / 1000:.1f} giây")]
rounds = {k for _, _, k in rows} | {"ten-moi-none", "mat-dien-45-giay", "chung"}
events = [e for e in run["events"] if e["round"] in rounds and e["event"] not in ("CONFIG", "CONTAINER", "LOG")]
write(HERE, SLUG, "where_to_resume", "B", "Hai lần cúp điện: một tô phở dư và một bác xe ôm không có gì",
      "B được 2/4 phiếu (A 1, C 1) và điểm trung bình cao nhất; ít lặp cách kể bài 05 nhất. Mượn vài câu của A và C.", run, events, observations)
