"""FINAL.md + lượt chạy thật -> story.json, evidence.json, pacing.json của bài 04."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[6] / "tools/longform"))
from script import LONG, obs, write

SLUG = "04-same-name"
run = json.loads((LONG / "videos" / SLUG / "replay.json").read_text())
R = run["rounds"]
old, same, reset, fix, month = (R[k] for k in ("co-nguoi-doc-lai", "trung-ten", "keo-dai-cua-bep", "tinh-lai", "mot-thang"))
fourth = [R[f"vao-dan-{i}"]["steps"] for i in range(1, 6)]
lost = sum(any(not books for who, books in steps[3].items() if who != "bep-4") for steps in fourth)
observations = [
    obs("Tên nhóm mới đọc lại lúc bếp đang nấu", "3.000 đơn cũ, 480 đơn mới", f"đọc {old['points_distinct']} đơn; bếp nấu {old['evening_distinct']}, bị chia lại {old['kitchen_revoked_during_evening']} lần"),
    obs("Trùng tên nhóm với bếp", "240 đơn tối", f"{same['never_cooked']} đơn không ai nấu; ứng dụng trùng tên nhận {same['same_name_points_read']}, đơn trưa {same['same_name_points_read_from_noon']}"),
    obs("Đổi sang tên riêng", "510 đơn", f"đọc {same['own_name_points_read']} đơn"),
    obs("Dời offset nhóm bếp lúc bếp mở", "240 đơn", "Kafka từ chối, nấu lại 0 đơn"),
    obs("Dời offset nhóm bếp lúc bếp tắt", "240 đơn", f"nấu lại {reset['cooked_again_after_reopen']} đơn"),
    obs("Bản lỗi quên bún chả", "600 đơn, 60 khách", f"{fix['customers_wrong_before']} khách sai điểm"),
    obs("Tua tại chỗ", "600 đơn, 60 khách", f"{fix['in_place_customers_wrong']} khách sai điểm; {fix['in_place_sms_second_time']} tin nhắn lặp"),
    obs("Tính riêng từ đầu sổ", "600 đơn, 60 khách", f"{fix['tinh-rieng-tu-dau_customers_wrong']} khách sai điểm; {fix['tinh-rieng-tu-dau_sms']} tin nhắn"),
    obs("Tính riêng từ lúc bản lỗi bật", "600 đơn, 60 khách", f"{fix['tinh-rieng-moc-muon_customers_wrong']} khách sai điểm"),
    obs("Tính riêng từ lúc tắt bản cũ, lùi 1 giây", "600 đơn, 60 khách", f"{fix['tinh-rieng_customers_wrong']} khách sai điểm"),
    obs("Bếp thứ tư vào nhóm classic, cách chia range", "5 lần ở lượt này", f"{lost} lần người cũ mất hết quyển"),
    obs("Sổ 30 ngày, giữ 7 ngày", "600 đơn", f"đọc từ đầu được {month['doc-tu-dau_read']} đơn")]
# Hình chỉ phát lại các phần này; đơn cũ đã làm từ trước không cần từng dòng.
rounds = ("co-nguoi-doc-lai", "trung-ten", "keo-dai-cua-bep", "tinh-lai", "vao-dan-1")
drop = ("CONFIG",)
events = [{k: v for k, v in e.items() if k not in ("member", "message")} for e in run["events"]
          if e["round"] in rounds and e["event"] not in drop and e["who"] not in ("khach-cu", "don-cu")
          and not (e["round"] == "co-nguoi-doc-lai" and e["event"] == "POINT" and int(e["order"][3:]) % 20)]
write(HERE, SLUG, "same_name", "B", "Điện thoại khách rung mười bốn lần vì lỗi điểm vừa được “sửa”",
      "B được 3/4 phiếu, A 1 phiếu. Bản chốt mượn cú lật “người thứ ba là ai” của A và cách ví tua phim của C.", run, events, observations)
