"""FINAL.md + lượt chạy thật -> story.json, evidence.json, pacing.json của bài 05."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[6] / "tools/longform"))
from script import LONG, obs, write

SLUG = "05-which-setting"
run = json.loads((LONG / "videos" / SLUG / "settings.json").read_text())
R = run["rounds"]
name = lambda k: f"ứng dụng xưng tên {R[k]['effective_group'][0]}; bếp thấy {R[k]['cooked']}, tích điểm nhận {R[k]['points']}"
batch = lambda k: f"giá trị thật {R[k]['effective_max_poll_records'][0]}; bếp phụ chờ {R[k]['helper_waited_ms'] / 1000:.1f} giây; nấu {' / '.join(map(str, R[k]['per_kitchen'].values()))}"
party = lambda k: f"{R[k]['told_received']} được báo đã nhận, {R[k]['told_error']} thấy lỗi, sổ có {R[k]['in_book']}"
observations = [
    obs("Tệp ghi tên nhóm tích điểm, nhãn trong code ghi bếp", "120 đơn", name("ten-theo-id")),
    obs("Như trên, dặn nhãn không phải tên nhóm", "120 đơn", name("ten-tach-id")),
    obs("Không ai ghi số đơn mỗi mẻ", "400 đơn dồn sẵn", batch("khong-ghi")),
    obs("Ghi 10 nhầm ngăn", "400 đơn dồn sẵn", batch("sai-tang") + f"; {R['sai-tang']['warnings']} cảnh báo"),
    obs("Ghi 10 thiếu chữ s", "400 đơn dồn sẵn", batch("sai-chinh-ta") + "; chỉ có dòng INFO"),
    obs("Tệp ghi 10, biến môi trường ghi 500", "400 đơn dồn sẵn", batch("bien-moi-truong")),
    obs("Ghi 10 đúng ngăn", "400 đơn dồn sẵn", batch("dung-cho")),
    obs("Tệp và biến môi trường 500, chỗ nhận đơn 10", "400 đơn dồn sẵn", batch("ghi-trong-code")),
    obs("Địa chỉ Kafka trả lời không tới được", "4 đơn", party("dia-chi-sai")),
    obs("Đơn tiệc 1,5 MB, chưa nới gì", "20 khách", party("nhu-cu")),
    obs("Chỉ nới ứng dụng", "20 khách", party("chi-noi-ung-dung")),
    obs("Chỉ nới bộ sổ", "20 khách", party("chi-noi-so")),
    obs("Nới ứng dụng, đợi Kafka trả lời rồi mới báo", "20 khách", party("doi-tra-loi")),
    obs("Nới ứng dụng, xóa số riêng của bộ sổ", "20 khách", party("bo-rieng-cua-so"))]
# Hình chỉ phát lại các buổi này; danh sách 120 giá trị giữ của client trần và bếp.
rounds = ("chung", "ten-theo-id", "ten-tach-id", "khong-ghi", "bien-moi-truong", "dung-cho", "dia-chi-sai", "dia-chi-dung",
          "nhu-cu", "chi-noi-ung-dung", "chi-noi-so", "doi-tra-loi", "bo-rieng-cua-so")
events = [e for e in run["events"] if e["round"] in rounds and e["event"] != "LOG"]
write(HERE, SLUG, "which_setting", "C", "Khoa đứng khoanh tay cạnh bếp ngập đơn và bị tưởng là lười",
      "A và C mỗi bản 2/4 phiếu, điểm trung bình bằng nhau. Chọn khung C vì kể xuôi thời gian, không lặp cách mở của bài 04, đúng kỹ thuật nhất; bữa tiệc mừng thọ của chú Thịnh lấy từ A, vài câu lấy từ B.", run, events, observations)
